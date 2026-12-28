// Functional unit checks. Run in a new scratch directory, without real inputs.
#include "common/util.h"
#include "circuit/Circuit.h"
#include "lowMC/LowMC.h"
#include "lowMC/lowmcDecGmw.h"
#include "shuffle/ShareCorrelationGen.h"
#include "shuffle/MShuffle.h"
#include <volePSI/fileBased.h>
#include <algorithm>
#include <filesystem>
#include <stdexcept>
#include <iostream>

static void require(bool ok, const char* check) {
    if (!ok) throw std::runtime_error(check);
}

int main() try {
    // Check the low and high halves separately before the inverse conversion.
    for (u64 a : {0ull, 1ull, 42ull, 0xffffffffffffffffull}) {
        block b = oc::toBlock(~a, a), restored;
        mblock bits;
        blockToBitset(b, bits);
        require((bits >> 64).to_ullong() == ~a, "upper half");
        bitsetToBlock(bits, restored);
        require(restored == b, "conversion");
        const auto original = bits;
        mblockReverse(bits);
        mblockReverse(bits);
        require(bits == original, "reverse twice");
    }
    require(volePSI::hexToBlock("0000000000000000000000000000002a") == oc::toBlock(42),
            "CSV order");
    std::cout << "PASS  U1  block / bitset / CSV" << std::endl;

    // The implementation uses dst[i] = src[pi[i]].
    std::vector<u32> pi{2, 0, 1};
    std::vector<block> input{oc::toBlock(4), oc::toBlock(5), oc::toBlock(6)};
    permute(pi, input);
    require(input[0] == oc::toBlock(6) && input[1] == oc::toBlock(4) &&
            input[2] == oc::toBlock(5), "permutation");
    std::cout << "PASS  U2  permutation" << std::endl;

    // Validate the circuit dimensions used to compute each triple file length.
    auto sbox = inverse_of_S_box_layer(numofboxes);
    require(sbox.mNonlinearGateCount == 30, "inverse S-boxes");
    for (u32 lg : {10u, 14u}) {
        auto cmp = lessthanN(1u << lg);
        require(cmp.mNonlinearGateCount == 127 - lg, "comparison");
    }
    std::cout << "PASS  U3  circuit gate counts" << std::endl;

    // Round trips exercise the bundled implementation on synthetic values.
    LowMC cipher(7);
    for (u64 i : {0ull, 1ull, 1023ull, 65535ull}) {
        cipher.set_key(keyblock(17 + i));
        mblock msg(i);
        const auto initial = msg;
        cipher.encrypt(msg);
        cipher.decrypt(msg);
        require(msg == initial, "LowMC round trip");
    }
    std::cout << "PASS  U4  LowMC round trip" << std::endl;

    // Confirm both ends and a middle role load the same material as the writer.
    std::filesystem::create_directories("sc");
    const u32 m = 256;
    ShareCorrelation sc(3, m);
    require(!std::filesystem::exists("sc/unit_3_256_P1"), "use a fresh directory");
    sc.generate();
    sc.writeToFile("unit");
    require(sc.exist("unit"), "SC files");
    for (u32 i = 0; i < 3; ++i) {
        MShuffleParty p(i, 3, m);
        p.getShareCorrelation("unit");
        require(p.mPi == sc.mPi[i], "pi reload");
        std::sort(p.mPi.begin(), p.mPi.end());
        for (u32 j = 0; j < m; ++j) require(p.mPi[j] == j, "bijection");
        if (i != 0) require(p.ma == sc.ma[i - 1], "a");
        if (i != 2) require(p.maprime == sc.maprime[i] && p.mb == sc.mb[i], "a' and b");
        if (i == 2) require(p.mdelta == sc.mdelta, "delta");
    }
    sc.release();
    require(sc.mPi.empty() && sc.mdelta.empty(), "release");
    std::cout << "PASS  U5  share correlation / all roles" << std::endl;
    return 0;
} catch (const std::exception& error) {
    std::cerr << "FAIL  " << error.what() << std::endl;
    return 1;
}

// In-process component checks with independent, in-memory coproto endpoints.
// No TCP ports or third-party data are used. Run only in a fresh scratch dir.
#include "circuit/TripleGen.h"
#include "mpso/MPSU.h"
#include "shuffle/ShareCorrelationGen.h"
#include "shuffle/MShuffle.h"
#include <coproto/Socket/LocalAsyncSock.h>
#include <filesystem>
#include <future>
#include <iostream>
#include <stdexcept>

static void check(bool ok, const char* msg) {
    if (!ok) throw std::runtime_error(msg);
}
using Channels = std::vector<std::vector<Socket>>;
static Channels mesh() {
    Channels ch(3);
    for (u32 i=0; i<3; ++i) for (u32 j=i+1; j<3; ++j) {
        auto pair = coproto::LocalAsyncSocket::makePair();
        ch[i].push_back(pair[0]);
        ch[j].push_back(pair[1]);
    }
    return ch;
}

static void shuffle_check() {
    constexpr u32 m = 256;
    ShareCorrelation sc(3, m);
    sc.generate();
    sc.writeToFile("perm");
    auto ch = mesh();
    std::vector<std::vector<block>> x(3, std::vector<block>(m));
    std::vector<block> truth(m, ZeroBlock);
    for (u32 r=0; r<3; ++r) for (u32 i=0; i<m; ++i) {
        x[r][i] = oc::toBlock(5*r+i);
        truth[i] ^= x[r][i];
    }
    for (auto &pi : sc.mPi) permute(pi, truth);
    std::vector<std::future<void>> jobs;
    for (u32 r=0; r<3; ++r) jobs.push_back(std::async(std::launch::async, [&,r] {
        MShuffleParty p(r, 3, m);
        p.getShareCorrelation("perm");
        coproto::sync_wait(p.run(ch[r], x[r]));
    }));
    for (auto &j : jobs) j.get();
    for (u32 i=0; i<m; ++i)
        check((x[0][i]^x[1][i]^x[2][i]) == truth[i], "shuffle reconstruction");
    std::cout << "PASS  C1  shuffle reconstruction: 256 slots" << std::endl;
}

static void membership_check() {
    constexpr u32 n = 1024;
    auto pair = coproto::LocalAsyncSocket::makePair();
    auto t = std::async(std::launch::async, [&] {
        twoPartyTripleGen(0, 1, n, 1, pair[0], "pair");
    });
    twoPartyTripleGen(1, 0, n, 1, pair[1], "pair");
    t.get();
    for (auto name : {"P12","P21"}) {
        check(std::filesystem::file_size(std::string("triple/pair_1024_")+name)
              == 367104, "triple length");
    }
    std::cout << "PASS  C2  directional triple lengths" << std::endl;
    LowMC holder(13), query(9);
    std::vector<block> keys(n), rhs(n), ct(n);
    for (u32 i=0; i<n; ++i) {
        keys[i]=oc::toBlock(i);
        rhs[i]=oc::toBlock(i+n/2);
        mblock v(i);
        holder.encrypt(v);
        bitsetToBlock(v, ct[i]);
    }
    Baxos table;
    table.init(n, binSize, w, ssp, PaxosParam::GF128, ZeroBlock);
    std::vector<block> okvs(table.size());
    PRNG random(sysRandomSeed());
    table.solve<block>(keys, ct, okvs, &random, 1);
    BitVector a, b;
    auto sender = std::async(std::launch::async, [&] {
        mqssPMTSend(n, holder, a, okvs, pair[0], 1, "triple/pair_1024_P12");
    });
    mqssPMTRecv(rhs, query, b, pair[1], 1, "triple/pair_1024_P21");
    sender.get();
    check(a.size()==n && b.size()==n,"membership vector");
    for (u32 i=0; i<n; ++i) check((a[i]^b[i]) == (i<n/2), "membership bit");
    std::cout << "PASS  C3  mq-ssPMT: 512 members + 512 nonmembers" << std::endl;
}

// Exercise the public C++ function directly with three injected local sockets.
// Assert the complete leader result, including multiplicity, and both empty clients.
static void api_check() {
    constexpr u32 n = 1024;
    ShareCorrelation sc(3, 2*n);
    sc.generate();
    sc.writeToFile();
    auto ch = mesh();
    for (u32 i=0; i<3; ++i) for (u32 j=i+1; j<3; ++j) {
        auto job = std::async(std::launch::async, [&,i,j] {
            twoPartyTripleGen(i, j, n, 1, ch[i][j-1], "triple_3");
        });
        twoPartyTripleGen(j, i, n, 1, ch[j][i], "triple_3");
        job.get();
    }
    std::vector<std::future<std::vector<block>>> jobs;
    for (u32 r=0; r<3; ++r) jobs.push_back(std::async(std::launch::async, [&,r] {
        std::vector<block> values(n);
        for (u32 i=0; i<n; ++i) values[i]=oc::toBlock(2*i+2*r);
        return MPSUParty(r, 3, n, values, 1, false, false, ch[r]);
    }));
    auto result = jobs[0].get();
    check(jobs[1].get().empty() && jobs[2].get().empty(), "client output");
    std::vector<u64> actual;
    for (auto b : result) {
        check(b.get<u64>(1) == 0, "upper half");
        actual.push_back(b.get<u64>(0));
    }
    std::sort(actual.begin(), actual.end());
    check(actual.size()==n+2, "union length");
    for (u32 i=0; i<n+2; ++i) check(actual[i]==2*i, "union element");
    std::cout << "PASS  C4  MPSUParty: leader exact / clients empty" << std::endl;
}

int main() try {
    check(std::filesystem::create_directory("sc"), "use fresh directory");
    check(std::filesystem::create_directory("triple"), "use fresh directory");
    shuffle_check();
    membership_check();
    api_check();
    return 0;
} catch(const std::exception& e) {
    std::cerr << "FAIL  " << e.what() << std::endl;
    return 1;
}

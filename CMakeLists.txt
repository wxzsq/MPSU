cmake_minimum_required(VERSION 3.15)
project(MPSU LANGUAGES CXX)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()
find_package(volePSI REQUIRED HINTS "${PROJECT_SOURCE_DIR}/libvolepsi")
find_package(Threads REQUIRED)
set(MPSU_SRC "${PROJECT_SOURCE_DIR}/src")
set(MPSU_VENDOR "${PROJECT_SOURCE_DIR}/supply-chain/third-party/volepsi")

add_library(mpsu_core STATIC
    src/common/util.cpp
    src/circuit/Circuit.cpp
    src/circuit/TripleGen.cpp
    src/lowMC/LowMC.cpp
    src/lowMC/lowmcDecGmw.cpp
    src/mpso/MPSI.cpp
    src/mpso/MPSU.cpp
    src/mpso/mqssPMT.cpp
    src/mpso/ssVODM.cpp
    src/shuffle/MShuffle.cpp
    src/shuffle/ShareCorrelationGen.cpp
)
target_compile_features(mpsu_core PUBLIC cxx_std_17)
target_include_directories(mpsu_core BEFORE PUBLIC "${MPSU_SRC}" "${MPSU_VENDOR}")
target_link_libraries(mpsu_core PUBLIC visa::volePSI Threads::Threads)

add_executable(main src/mpso/main.cpp)
target_link_libraries(main PRIVATE mpsu_core)

include(CTest)
if(BUILD_TESTING)
    find_package(Python3 3.8 REQUIRED COMPONENTS Interpreter)
    foreach(name IN ITEMS testBeaver unit components)
        if(name STREQUAL "testBeaver")
            set(file Beaver_test)
        else()
            set(file "${name}")
        endif()
        add_executable(${name} test/testcase/${file}.cpp)
        target_link_libraries(${name} PRIVATE mpsu_core)
    endforeach()
    set(cases "${PROJECT_SOURCE_DIR}/test/testcase")
    foreach(name IN ITEMS unit components)
        add_test(NAME ${name} COMMAND "${Python3_EXECUTABLE}" -B
            "${cases}/run_isolated.py" "$<TARGET_FILE:${name}>")
    endforeach()
    add_test(NAME csv-format COMMAND "${Python3_EXECUTABLE}" -B "${cases}/test_csv.py")
    foreach(case IN ITEMS overlap same disjoint high large)
        if(case STREQUAL "large")
            set(opts --lg 14 --threads 4)
        else()
            set(opts --case ${case})
        endif()
        add_test(NAME mpsu-${case} COMMAND "${Python3_EXECUTABLE}" -B
            "${cases}/run_mpsu.py" --exe "$<TARGET_FILE:main>" ${opts})
        set_tests_properties(mpsu-${case} PROPERTIES RESOURCE_LOCK mpsu_ports TIMEOUT 600)
    endforeach()
endif()

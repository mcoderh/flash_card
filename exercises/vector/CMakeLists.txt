cmake_minimum_required(VERSION 3.20)

project(vector_exercises LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(VECTOR_EXERCISES_SANITIZE "Build and run tests with ASan/UBSan" ON)

if(MSVC)
    set(VECTOR_WARNINGS /W4 /WX)
else()
    set(VECTOR_WARNINGS -Wall -Wextra -Wpedantic -Werror)
endif()

if(VECTOR_EXERCISES_SANITIZE AND CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    add_compile_options(-fsanitize=address,undefined -fno-omit-frame-pointer)
    add_link_options(-fsanitize=address,undefined)
endif()

enable_testing()

set(VECTOR_EXERCISES
    01_build
    02_api_drill
    03_bug_hunt
    04_probe
    05_capstone
)

foreach(name IN LISTS VECTOR_EXERCISES)
    # Exercise skeletons compile but their embedded tests fail until completed.
    add_executable(${name}_exercise EXCLUDE_FROM_ALL "problems/${name}.cpp")
    target_compile_options(${name}_exercise PRIVATE ${VECTOR_WARNINGS})

    # Reference solutions are the CTest fixtures.
    add_executable(${name}_solution "solutions/${name}.cpp")
    target_compile_options(${name}_solution PRIVATE ${VECTOR_WARNINGS})
    add_test(NAME ${name} COMMAND ${name}_solution)
endforeach()

message(STATUS "Configured vector exercises; run: ctest --test-dir <build> --output-on-failure")

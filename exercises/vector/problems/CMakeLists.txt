cmake_minimum_required(VERSION 3.20)

project(vector_work LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

option(VECTOR_WORK_SANITIZE "Build and test with ASan/UBSan" ON)

if(MSVC)
    set(VECTOR_WARNINGS /W4 /WX)
else()
    set(VECTOR_WARNINGS -Wall -Wextra -Wpedantic -Werror)
endif()

if(VECTOR_WORK_SANITIZE AND CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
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
    if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/${name}.cpp")
        add_executable(${name} "${name}.cpp")
        target_compile_options(${name} PRIVATE ${VECTOR_WARNINGS})
        add_test(NAME ${name} COMMAND ${name})
    endif()
endforeach()

message(STATUS "Configured work exercises; build with: cmake --build <build> -j")

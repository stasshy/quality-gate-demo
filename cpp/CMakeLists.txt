cmake_minimum_required(VERSION 3.20)
project(orders_cpp LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(orders_cpp src/discount.cpp src/legacy_report.cpp)
target_include_directories(orders_cpp PUBLIC include)

enable_testing()
add_executable(test_discount tests/test_discount.cpp)
target_link_libraries(test_discount PRIVATE orders_cpp)
add_test(NAME test_discount COMMAND test_discount)

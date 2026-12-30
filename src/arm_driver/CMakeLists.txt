cmake_minimum_required(VERSION 3.20)
project(arm_driver)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 17)
endif()
add_compile_options(-Wall -Wextra -Wpedantic)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(std_srvs REQUIRED)

add_executable(driver src/driver.cpp)
target_include_directories(driver PRIVATE include)
target_link_libraries(driver rclcpp::rclcpp ${geometry_msgs_TARGETS} ${std_srvs_TARGETS})

install(TARGETS driver DESTINATION lib/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_motion test/test_motion.cpp)
  target_include_directories(test_motion PRIVATE include)
endif()

ament_package()

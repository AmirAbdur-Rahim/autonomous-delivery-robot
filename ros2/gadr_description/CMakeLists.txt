cmake_minimum_required(VERSION 3.8)
project(gadr_description)
find_package(ament_cmake REQUIRED)
install(DIRECTORY launch rviz urdf DESTINATION share/${PROJECT_NAME}
        PATTERN "__pycache__" EXCLUDE)
ament_package()

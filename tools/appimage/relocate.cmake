# SPDX-License-Identifier: LGPL-2.1-or-later
cmake_minimum_required(VERSION 3.20)
if(NOT EXISTS "AppRun" OR NOT EXISTS "usr/lib64/Implicit.so")
    message(FATAL_ERROR "Run only in the staged AppDir")
endif()
# The loader is given this AppDir's library directory by AppRun.
# Remove install-prefix and development RUNPATHs in the staged copies only.
file(GLOB_RECURSE binaries LIST_DIRECTORIES false
    "usr/bin/*" "usr/libexec/*" "usr/*.so" "usr/*.so.*")
foreach(binary IN LISTS binaries)
    if(IS_SYMLINK "${binary}")
        continue()
    endif()
    file(READ "${binary}" magic OFFSET 0 LIMIT 4 HEX)
    if(magic STREQUAL "7f454c46")
        file(RPATH_REMOVE FILE "${binary}")
    endif()
endforeach()

# Tomb Raider (USA (NTSC), SLUS-00152): self-compile setup host on the kit framework.
# The game C comes from the player's own disc (psxrecomp_cli.py generate) and is never committed.
cmake_minimum_required(VERSION 3.20)
set(PSXRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/psxrecomp" CACHE PATH "Path to psxrecomp")
if(NOT EXISTS "${PSXRECOMP_ROOT}/runtime/runtime.cmake")
    message(FATAL_ERROR "psxrecomp is missing. Run: git submodule update --init --recursive")
endif()

project(Tomb_Raider LANGUAGES C CXX)

set(PSX_SETUP_WIZARD ON CACHE BOOL
    "First-run setup wizard + Generate & rebuild in the launcher" FORCE)
# Without this the launcher does not make an HD pack: the switch goes on and nothing happens. Every mod preparer of the game must do without
# window, OpenGL and main-thread services.
set(PSX_LAUNCHER_MOD_COMMIT_WORKER_SAFE ON CACHE BOOL
    "Run mod preparation on the launcher's worker, with progress" FORCE)
include("${PSXRECOMP_ROOT}/runtime/runtime.cmake")

# A program for players leaves out the engine's diagnostic recorders: they read the video memory back at each field and fill up to 600 MB (rule C50).
# Set after runtime.cmake, whose release mode wants every BIOS translated already, which a setup kit cannot have. For development: -DPSX_BUILD_MODE=quick.
if(NOT PSX_BUILD_MODE AND NOT PSX_DEBUG_TOOLS)
    set(PSX_BUILD_MODE release)
endif()

# Code that the game loads later (overlays) is translated ahead of time when aot/overlays.json lists it.
set(_overlays)
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/aot/overlays.json")
    set(_overlays GAME_OVERLAY_STATIC_C "${CMAKE_CURRENT_SOURCE_DIR}/generated/overlays_static.c")
endif()

psxrecomp_add_game_runtime(psx-runtime
    PRELOADED_MODS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/mods/preloaded"
    ENABLE_SETUP_WIZARD
    TCP_DEBUG_RELEASE       # opens no port by itself: only PSX_DEBUG_SERVER=1 or the TCP Debug Server mod, for the tests of a kit
    WINDOW_TITLE "Tomb Raider"
    EXE_NAME "Tomb_Raider"
    DEFAULT_GAME_CONFIG_PATH "game.toml"
    MAX_PLAYERS 1
    APP_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/psxrecomp.ico"
    # The overlay entry must stay before CODEGEN_SETUP_SOURCES (multi-value).
    ${_overlays}
    GEN_MARKER "generated/SLUS_001.52_dispatch.c"
    GEN_FULL_GLOB "generated/SLUS_001.52_full_*.c"
    CODEGEN_SETUP_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/codegen_setup.c"
)

# HD textures made from the player's disc (tr1.hd-textures): it runs tools/assets/tr1_hdpack.py with the Python that builds the game.
find_package(Python3 COMPONENTS Interpreter)
# The launcher makes the pack again when its version is not the tool's: the tool's VERSION is the only place where it is written.
set(_tool "${CMAKE_CURRENT_SOURCE_DIR}/tools/assets/tr1_hdpack.py")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${_tool}")
file(STRINGS "${_tool}" _pack_version REGEX "^VERSION = [0-9]+")
string(REGEX MATCH "[0-9]+" _pack_version "${_pack_version}")
if(_pack_version STREQUAL "")
    message(FATAL_ERROR "no VERSION in ${_tool}")
endif()
target_sources(psx-runtime PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/mods/plugins/tr1_hd_textures.cpp")
target_compile_definitions(psx-runtime PRIVATE "TR1_PYTHON=\"${Python3_EXECUTABLE}\"" "TR1_SOURCE_DIR=\"${CMAKE_CURRENT_SOURCE_DIR}\"" "TR1_PACK_VERSION=${_pack_version}")

foreach(_cfg game.toml game_options.toml)
    add_custom_command(TARGET psx-runtime POST_BUILD
        COMMAND ${CMAKE_COMMAND} -E copy_if_different
            "${CMAKE_CURRENT_SOURCE_DIR}/${_cfg}" "$<TARGET_FILE_DIR:psx-runtime>/${_cfg}"
        VERBATIM)
endforeach()

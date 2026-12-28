# Platform arc closure

The platform gate is `platform/check-platform.sh`. It checks the host ABI, builds through `talma_build.sh`, and verifies the assembler and compiler paths used by the consolidated gate. CI retains the `platform-arm64` job on `ubuntu-24.04-arm` with its 15-minute timeout. This reset changes the gate organization, not the platform library or probe source bytes.

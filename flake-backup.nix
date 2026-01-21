
{
  description = "Python SDR dev environment (HackRF + PyQtGraph)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-parts.url = "github:hercules-ci/flake-parts";
    systems.url = "github:nix-systems/default";
  };

  outputs = inputs@{ flake-parts, nixpkgs, ... }:
    flake-parts.lib.mkFlake { inherit inputs; } {
      systems = import inputs.systems;

      perSystem = { pkgs, ... }: {
        
      devShells.default = pkgs.mkShell {
        packages = with pkgs; [
          # Python
          python312
          uv

          # SDR
          python312Packages.soapysdr-with-plugins
          soapyhackrf
          hackrf

          # OpenGL stack (REQUIRED)
          libglvnd
          mesa
          mesa.drivers

          # Qt
          qt6.qtbase
          qt6.qtwayland
          qt6.qttools
          qt6.qtsvg
        ];

        env = {
          UV_VENV_PATH = ".venv";

          QT_QPA_PLATFORM = "wayland;xcb";

          LIBGL_DRIVERS_PATH =
            "${pkgs.mesa.drivers}/lib/dri";

          __EGL_VENDOR_LIBRARY_DIRS =
            "${pkgs.mesa.drivers}/share/glvnd/egl_vendor.d";
        };

        shellHook = ''
          echo "Python: $(python --version)"
          echo "uv: $(uv --version)"
          echo "GL drivers:"
          ls ${pkgs.mesa.drivers}/lib/dri | head -n 3
        '';
      };
      };
    };
}

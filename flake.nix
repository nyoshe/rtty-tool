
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

            # OpenGL 
            libxkbcommon
            libglvnd
            mesa

            # Qt
            qt6.qtbase
            qt6.qtwayland
          ];

          env = {
            UV_VENV_PATH = ".venv";
            QT_QPA_PLATFORM = "wayland;xcb";

            # REQUIRED
            LD_LIBRARY_PATH = 
              "${pkgs.libglvnd}/lib:${pkgs.mesa}/lib:${pkgs.libxkbcommon}/lib";
          };
        };
      };
    };
}

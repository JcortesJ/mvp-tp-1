{
  description = "Development environment for the MDP parser and simulator";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { nixpkgs, ... }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
          python = pkgs.python314;
          # Tk is a separately packaged standard-library module in Nixpkgs.
          tkinter = python.pkgs.tkinter;
        in
        {
          default = pkgs.mkShell {
            packages = [ python pkgs.uv pkgs.graphviz pkgs.antlr4_13 ];

            UV_PYTHON = "${python}/bin/python3";
            UV_PYTHON_DOWNLOADS = "never";

            shellHook = ''
              export PYTHONPATH="${tkinter}/${python.sitePackages}''${PYTHONPATH:+:$PYTHONPATH}"
              ${pkgs.lib.optionalString pkgs.stdenv.hostPlatform.isLinux ''
                # PyPI wheels need these libraries at runtime on NixOS.
                export LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath [ pkgs.stdenv.cc.cc.lib pkgs.zlib ]}''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
              ''}
              echo "MDP environment ready. Install Python dependencies: uv sync --locked"
              echo "Run the simulator: uv run python mdp.py ex.mdp"
            '';
          };
        });
    };
}

"""Check a 01.01 workspace against the published patch before rebuilding."""
from pathlib import Path
from catalog import read_languages, key
from compass_asset import digest

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "Media/level2": "077a5dc7c83b0c0b77d2eed8e1e8314b10214e99d0ff205bc11239c4470dcd84",
    "Media/level3": "b585a8a9bb1567a1e1aa80da6d633ff1d7a150e97fc3543d86c8855fb0060f0e",
    "Media/level4": "a21630c81c42c9477da795fd2d4ae16497a85e45aba0c0d65c834a1ca1693f27",
    "Media/level5": "25399cfd14e574b1a1153896b2849c7d989d9124b7b4fd843d83924f7e7aa2ff",
    "Media/level6": "1e86453e5581693fc033172611f93853f458ba7df6d4b4b7f50f3bd7368cd550",
    "Media/level7": "156c37944ebae5f8ffbae964c74ab1e62f2b57cc2bc16f48719e68aba0dd7e68",
    "Media/level8": "79a4f322c9ab076d5318721b89a313c98652fccc208a62edb22bb67b83db36fb",
    "Media/level9": "6ec1062d7a06a9912bc0390ef55a54a91e8345c50bcdd8d6178ee9055161a710",
    "Media/Modules/Il2CppUserAssemblies.prx": "7030e0d275f1647a937fcd37ee1a6c3b0b98ee41dbea2c95da733fb28990a48a",
    "Media/sharedassets3.assets": "67f5a65bcf0dce7d50dc6d27166411dfe0b27220ed32fa9f6f4e4e068d7ad89f",
    "sce_sys/param.sfo": "a2107ef5370ab6ffbc50db91056372249bf37a91ca10554882125fba6a184c45",
    "EN.bin": "952f1e02f83d597206da07cf4e9a4593973287a85e17b9622c59f1b5800b9b15",
}


def check_catalog():
    items = read_languages()
    if len({key(row["en"]) for row in items}) != 607:
        raise ValueError("English lookup collision")
    print("607 unique keys and seven complete language files")


def check_inputs(directory):
    for name, expected in INPUTS.items():
        if digest(directory / name) != expected:
            raise ValueError(f"Unexpected input: {name}")
    print("Verified the release inputs and the English base header")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-only", action="store_true")
    options = parser.parse_args()
    check_catalog()
    if not options.catalog_only:
        check_inputs(ROOT / "selector")

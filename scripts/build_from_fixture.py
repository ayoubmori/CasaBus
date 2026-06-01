from casabus_casablanca.cli import main


if __name__ == "__main__":
    raise SystemExit(
        main(
            [
                "build-from-fixture",
                "--input",
                "tests/fixtures/route_detail_l005.json",
                "--output",
                "data/output/l005_from_fixture.json",
            ]
        )
    )

"""Regression coverage for Pillow CVE-2026-137940.

The upstream Pillow fix is pinned in requirements.txt to commit
f1d7ae17507a9131ee5f7599dd045a6ef4d40e08. pip-audit cannot resolve that
Git-sourced development build against its PyPI advisory database, so this
test exercises the vulnerable ImageMath operations directly.
"""

from PIL import Image, ImageMath


def test_imagemath_int32_min_division_by_negative_one_does_not_crash():
    minimum = Image.new("I", (1, 1), -(2**31))
    negative_one = Image.new("I", (1, 1), -1)

    result = ImageMath.lambda_eval(
        lambda args: args["minimum"] / args["negative_one"],
        minimum=minimum,
        negative_one=negative_one,
    )

    assert result.getpixel((0, 0)) == -(2**31)


def test_imagemath_int32_min_modulo_negative_one_does_not_crash():
    minimum = Image.new("I", (1, 1), -(2**31))
    negative_one = Image.new("I", (1, 1), -1)

    result = ImageMath.lambda_eval(
        lambda args: args["minimum"] % args["negative_one"],
        minimum=minimum,
        negative_one=negative_one,
    )

    assert result.getpixel((0, 0)) == 0

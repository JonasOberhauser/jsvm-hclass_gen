"""HClass Generator Module for ArkSteed JIT Validation.

Generates HClass configuration specifications for testing the JIT compiler
with different object shapes and property layouts.

The generated configurations are consumed by the arksteed_jit_codegen tool
via the --properties flag to create HClasses with varying numbers of
inlined properties.

Usage:
    python3 -m hclass_gen [-s SEED] [-n COUNT] [-o OUTPUT]
"""

import argparse
import json
import random
import sys

PROPERTY_NAMES = [
    "x", "y", "z", "a", "b", "c", "d", "e", "f", "g",
    "h", "i", "j", "k", "l", "m", "n", "o", "p", "q",
    "name", "value", "id", "type", "data", "key", "item",
    "result", "count", "offset", "length", "width", "height",
]

HCLASS_TYPES = [
    "monomorphic",
    "polymorphic_2",
    "polymorphic_4",
    "polymorphic_8",
    "polymorphic_16",
]


class HClassConfig:
    """Configuration for an HClass to be generated."""

    def __init__(self, num_properties=0, property_names=None, seed=None):
        self.num_properties = num_properties
        self.property_names = property_names or []
        self.seed = seed

    def to_dict(self):
        return {
            "num_properties": self.num_properties,
            "property_names": self.property_names,
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            num_properties=data.get("num_properties", 0),
            property_names=data.get("property_names", []),
            seed=data.get("seed"),
        )


class HClassGenerator:
    """Generate random HClass configurations."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.seed = seed

    def generate_monomorphic(self):
        """Generate a monomorphic HClass (0-2 properties)."""
        num_props = self.rng.randint(0, 2)
        names = self.rng.sample(PROPERTY_NAMES, min(num_props, len(PROPERTY_NAMES)))
        return HClassConfig(
            num_properties=num_props,
            property_names=names,
            seed=self.seed,
        )

    def generate_polymorphic(self, num_props=None):
        """Generate a polymorphic HClass (3-16 properties)."""
        if num_props is None:
            num_props = self.rng.randint(3, 16)
        num_props = min(num_props, len(PROPERTY_NAMES))
        names = self.rng.sample(PROPERTY_NAMES, num_props)
        return HClassConfig(
            num_properties=num_props,
            property_names=names,
            seed=self.seed,
        )

    def generate_from_type(self, hclass_type):
        """Generate an HClass configuration based on type string."""
        type_map = {
            "monomorphic": (0, 2),
            "polymorphic_2": (2, 2),
            "polymorphic_4": (4, 4),
            "polymorphic_8": (8, 8),
            "polymorphic_16": (16, 16),
        }
        lo, hi = type_map.get(hclass_type, (0, 5))
        num_props = self.rng.randint(lo, max(lo, hi))
        names = self.rng.sample(PROPERTY_NAMES, min(num_props, len(PROPERTY_NAMES)))
        return HClassConfig(
            num_properties=num_props,
            property_names=names,
            seed=self.seed,
        )

    def generate_random(self):
        """Generate a random HClass configuration."""
        hclass_type = self.rng.choice(HCLASS_TYPES)
        return self.generate_from_type(hclass_type)

    def generate_batch(self, count):
        """Generate a batch of HClass configurations."""
        configs = []
        for _ in range(count):
            configs.append(self.generate_random())
        return configs


def generate_tool_args(config):
    """Generate command-line arguments for arksteed_jit_codegen from a config.

    The tool currently supports --properties N to add N properties
    to the function HClass. The property names are determined by the
    tool internally (prop0, prop1, ...).
    """
    args = ["--properties", str(config.num_properties)]
    return args


def main():
    parser = argparse.ArgumentParser(
        description="HClass configuration generator for ArkSteed JIT validation"
    )
    parser.add_argument(
        "-s", "--seed",
        type=int,
        default=None,
        help="Random seed for reproducible generation",
    )
    parser.add_argument(
        "-n", "--count",
        type=int,
        default=1,
        help="Number of configurations to generate (default: 1)",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output file path (default: stdout)",
    )
    parser.add_argument(
        "-t", "--type",
        type=str,
        choices=HCLASS_TYPES + ["random"],
        default="random",
        help="HClass type to generate (default: random)",
    )
    args = parser.parse_args()

    seed = args.seed if args.seed is not None else int(__import__("time").time())
    gen = HClassGenerator(seed=seed)

    configs = []
    for _ in range(args.count):
        if args.type == "random":
            config = gen.generate_random()
        else:
            config = gen.generate_from_type(args.type)
        configs.append(config.to_dict())

    output = json.dumps(configs, indent=2)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
            f.write("\n")
    else:
        print(output)

    print(f"# seed={seed}", file=sys.stderr)


if __name__ == "__main__":
    main()
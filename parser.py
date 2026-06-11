import re
import json
from argparse import ArgumentParser, RawDescriptionHelpFormatter

class PowerOnParser:
    def __init__(self, file_content):
        self.content = file_content
        self.parsed_data = {
            "target": None,
            "includes": [],
            "variables": [],
            "print_blocks": []
        }

    def parse(self):
        # 1. Extract Target Core
        target_match = re.search(r"TARGET\s*=\s*(\w+)", self.content, re.IGNORECASE)
        if target_match:
            self.parsed_data["target"] = target_match.group(1)

        # 2. Extract #INCLUDE dependencies
        includes = re.findall(r"#INCLUDE\s+(\w+)", self.content, re.IGNORECASE)
        self.parsed_data["includes"] = includes

        # 3. Isolate and parse the DEFINE block
        define_block = re.search(r"DEFINE(.*?)END", self.content, re.DOTALL | re.IGNORECASE)
        if define_block:
            raw_vars = define_block.group(1).strip().split('\n')
            for line in raw_vars:
                line = line.strip()
                if line and "=" in line:
                    var_name, var_type = line.split("=", 1)
                    self.parsed_data["variables"].append({
                        "name": var_name.strip(),
                        "type": var_type.strip()
                    })

        # 4. Extract Column Mapping from PRINT block
        print_block = re.search(r"PRINT(.*?)END", self.content, re.DOTALL | re.IGNORECASE)
        if print_block:
            print_lines = print_block.group(1).strip().split('\n')
            for line in print_lines:
                line = line.strip()
                col_match = re.search(r"COL\s*=\s*(\d+)\s+(\w+)", line, re.IGNORECASE)
                if col_match:
                    self.parsed_data["print_blocks"].append({
                        "column": int(col_match.group(1)),
                        "field": col_match.group(2)
                    })

        return self.parsed_data
    
def parse_args():
    parser = ArgumentParser(
        description="PowerOn (RepGen) Lexical Parser Engine for Symitar .spec/.rep Files",
        formatter_class=RawDescriptionHelpFormatter
    )

    # Position 1: PowerOn ASCII file to be parsed
    parser.add_argument(
        "filepath",
        type=str,
        help="Path to the PowerOn ASCII file (.spec or .rep)"
    )
    
    # Optional Flag: Output formatting (Defaulting to structured JSON)
    parser.add_argument(
        "-o", "--output",
        type=str,
        choices=["json", "raw"],
        default="json",
        help="Output format to dump to the terminal (default: json)"
    )

    args = parser.parse_args()

    return args

def read_spec_from_file(filename):
    
    raw_data = None
    with open(filename, 'r', encoding='utf-8') as f:
        raw_data = f.read()

    return raw_data


if __name__ == "__main__":

    
    args = parse_args()

    spec = read_spec_from_file(args.filepath)


    parser = PowerOnParser(spec)
    result = parser.parse()
    
    # Print clean JSON directly to the terminal
    print(json.dumps(result, indent=2))
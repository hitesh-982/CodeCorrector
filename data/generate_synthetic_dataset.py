"""Generate synthetic dataset of 4000 buggy->fixed Python code examples."""

import json
import random
from pathlib import Path

# Bug templates with variations
BUG_TEMPLATES = {
    "index_error": [
        {
            "buggy": "def get_item(items, index):\n    return items[index]\n\nresult = get_item([1, 2, 3], 10)",
            "fixed": "def get_item(items, index):\n    if 0 <= index < len(items):\n        return items[index]\n    return None\n\nresult = get_item([1, 2, 3], 10)",
            "explanation": "Added bounds checking to prevent IndexError when accessing list with invalid index."
        },
        {
            "buggy": "def first_element(lst):\n    return lst[0]\n\nresult = first_element([])",
            "fixed": "def first_element(lst):\n    return lst[0] if lst else None\n\nresult = first_element([])",
            "explanation": "Added check for empty list before accessing first element to prevent IndexError."
        },
    ],
    "key_error": [
        {
            "buggy": "def get_value(data, key):\n    return data[key]\n\nresult = get_value({'a': 1}, 'b')",
            "fixed": "def get_value(data, key):\n    return data.get(key, None)\n\nresult = get_value({'a': 1}, 'b')",
            "explanation": "Used .get() method with default value to prevent KeyError when key doesn't exist."
        },
        {
            "buggy": "def extract_name(person):\n    return person['name']\n\nresult = extract_name({'age': 30})",
            "fixed": "def extract_name(person):\n    return person.get('name', 'Unknown')\n\nresult = extract_name({'age': 30})",
            "explanation": "Used .get() with default value to handle missing 'name' key gracefully."
        },
    ],
    "zero_division": [
        {
            "buggy": "def divide(a, b):\n    return a / b\n\nresult = divide(10, 0)",
            "fixed": "def divide(a, b):\n    if b == 0:\n        return None\n    return a / b\n\nresult = divide(10, 0)",
            "explanation": "Added check for zero divisor to prevent ZeroDivisionError."
        },
        {
            "buggy": "def average(numbers):\n    return sum(numbers) / len(numbers)\n\nresult = average([])",
            "fixed": "def average(numbers):\n    if not numbers:\n        return 0\n    return sum(numbers) / len(numbers)\n\nresult = average([])",
            "explanation": "Added check for empty list to prevent ZeroDivisionError when calculating average."
        },
    ],
    "type_error": [
        {
            "buggy": "def add_numbers(a, b):\n    return a + b\n\nresult = add_numbers(5, '10')",
            "fixed": "def add_numbers(a, b):\n    try:\n        return int(a) + int(b)\n    except (ValueError, TypeError):\n        return None\n\nresult = add_numbers(5, '10')",
            "explanation": "Added type conversion and error handling to prevent TypeError when adding incompatible types."
        },
        {
            "buggy": "def concat_strings(items):\n    return ''.join(items)\n\nresult = concat_strings([1, 2, 3])",
            "fixed": "def concat_strings(items):\n    return ''.join(str(item) for item in items)\n\nresult = concat_strings([1, 2, 3])",
            "explanation": "Convert items to strings before joining to prevent TypeError with non-string items."
        },
    ],
    "attribute_error": [
        {
            "buggy": "def get_length(obj):\n    return obj.length\n\nresult = get_length([1, 2, 3])",
            "fixed": "def get_length(obj):\n    return len(obj) if hasattr(obj, '__len__') else None\n\nresult = get_length([1, 2, 3])",
            "explanation": "Used len() function instead of .length attribute which doesn't exist for Python lists."
        },
        {
            "buggy": "def upper_case(text):\n    return text.upper()\n\nresult = upper_case(None)",
            "fixed": "def upper_case(text):\n    if text is None:\n        return ''\n    return str(text).upper()\n\nresult = upper_case(None)",
            "explanation": "Added None check and type conversion to prevent AttributeError."
        },
    ],
    "name_error": [
        {
            "buggy": "def calculate():\n    x = 10\n    y = 20\n    return x + y + z",
            "fixed": "def calculate():\n    x = 10\n    y = 20\n    z = 0\n    return x + y + z",
            "explanation": "Defined variable 'z' before using it to prevent NameError."
        },
        {
            "buggy": "def process_data():\n    result = value * 2\n    return result",
            "fixed": "def process_data(value=0):\n    result = value * 2\n    return result",
            "explanation": "Added 'value' as a function parameter to prevent NameError."
        },
    ],
    "value_error": [
        {
            "buggy": "def to_integer(s):\n    return int(s)\n\nresult = to_integer('abc')",
            "fixed": "def to_integer(s):\n    try:\n        return int(s)\n    except ValueError:\n        return None\n\nresult = to_integer('abc')",
            "explanation": "Added try-except to handle ValueError when converting non-numeric strings."
        },
        {
            "buggy": "def parse_number(text):\n    return float(text)\n\nresult = parse_number('not a number')",
            "fixed": "def parse_number(text):\n    try:\n        return float(text)\n    except ValueError:\n        return 0.0\n\nresult = parse_number('not a number')",
            "explanation": "Added error handling for ValueError when parsing invalid number strings."
        },
    ],
    "logic_error": [
        {
            "buggy": "def is_even(n):\n    return n % 2 == 1\n\nresult = is_even(4)",
            "fixed": "def is_even(n):\n    return n % 2 == 0\n\nresult = is_even(4)",
            "explanation": "Fixed logic error: even numbers have remainder 0, not 1, when divided by 2."
        },
        {
            "buggy": "def find_min(numbers):\n    min_val = 0\n    for num in numbers:\n        if num < min_val:\n            min_val = num\n    return min_val",
            "fixed": "def find_min(numbers):\n    if not numbers:\n        return None\n    min_val = numbers[0]\n    for num in numbers:\n        if num < min_val:\n            min_val = num\n    return min_val",
            "explanation": "Fixed logic error: initialize min_val with first element instead of 0 to handle all number ranges correctly."
        },
    ],
    "off_by_one": [
        {
            "buggy": "def print_range(n):\n    for i in range(1, n):\n        print(i)\n\nprint_range(5)",
            "fixed": "def print_range(n):\n    for i in range(1, n + 1):\n        print(i)\n\nprint_range(5)",
            "explanation": "Fixed off-by-one error: range should be (1, n+1) to include n in the output."
        },
        {
            "buggy": "def get_last_n(items, n):\n    return items[-n-1:]\n\nresult = get_last_n([1,2,3,4,5], 2)",
            "fixed": "def get_last_n(items, n):\n    return items[-n:]\n\nresult = get_last_n([1,2,3,4,5], 2)",
            "explanation": "Fixed off-by-one error in slicing: items[-n:] correctly gets last n elements."
        },
    ],
    "mutable_default": [
        {
            "buggy": "def append_to_list(item, lst=[]):\n    lst.append(item)\n    return lst",
            "fixed": "def append_to_list(item, lst=None):\n    if lst is None:\n        lst = []\n    lst.append(item)\n    return lst",
            "explanation": "Fixed mutable default argument bug by using None as default and creating new list inside function."
        },
        {
            "buggy": "def add_key(key, value, d={}):\n    d[key] = value\n    return d",
            "fixed": "def add_key(key, value, d=None):\n    if d is None:\n        d = {}\n    d[key] = value\n    return d",
            "explanation": "Fixed mutable default argument bug for dictionary to prevent shared state between function calls."
        },
    ],
}

# Variable name pools for randomization
VARIABLE_NAMES = {
    "list": ["items", "data", "values", "numbers", "elements", "collection", "array"],
    "dict": ["config", "settings", "params", "options", "metadata", "info", "record"],
    "string": ["text", "message", "content", "name", "label", "title", "description"],
    "number": ["count", "total", "sum", "value", "amount", "quantity", "size"],
    "index": ["idx", "i", "pos", "position", "index", "offset"],
}

def randomize_code(code_template, var_type="list"):
    """Randomize variable names in code template."""
    if var_type in VARIABLE_NAMES:
        old_names = ["items", "data", "lst", "numbers", "text", "value", "idx", "i"]
        new_name = random.choice(VARIABLE_NAMES[var_type])
        
        for old_name in old_names:
            if old_name in code_template:
                code_template = code_template.replace(old_name, new_name)
                break
    
    return code_template

def generate_variations(template, count):
    """Generate variations of a bug template."""
    variations = []
    
    for _ in range(count):
        # Determine variable type from template
        var_type = "list"
        if "dict" in template["buggy"] or "{" in template["buggy"]:
            var_type = "dict"
        elif "str" in template["buggy"] or "text" in template["buggy"]:
            var_type = "string"
        
        # Create variation with randomized names
        variation = {
            "buggy": randomize_code(template["buggy"], var_type),
            "fixed": randomize_code(template["fixed"], var_type),
            "explanation": template["explanation"]
        }
        variations.append(variation)
    
    return variations

def generate_synthetic_dataset(total_count=4000):
    """Generate synthetic dataset of buggy->fixed code examples."""
    dataset = []
    
    # Calculate how many examples per bug type
    bug_types = list(BUG_TEMPLATES.keys())
    examples_per_type = total_count // len(bug_types)
    
    for bug_type in bug_types:
        templates = BUG_TEMPLATES[bug_type]
        examples_per_template = examples_per_type // len(templates)
        
        for template in templates:
            # Generate variations
            variations = generate_variations(template, examples_per_template)
            dataset.extend(variations)
    
    # Add original templates to fill remaining slots
    while len(dataset) < total_count:
        bug_type = random.choice(bug_types)
        template = random.choice(BUG_TEMPLATES[bug_type])
        dataset.append(template)
    
    # Shuffle dataset
    random.shuffle(dataset)
    
    return dataset[:total_count]

def main():
    """Generate and save synthetic dataset."""
    print("Generating synthetic dataset of 4000 examples...")
    
    # Set random seed for reproducibility
    random.seed(42)
    
    # Generate dataset
    dataset = generate_synthetic_dataset(4000)
    
    # Save to file
    output_path = Path(__file__).parent / "synthetic_dataset.json"
    with open(output_path, 'w') as f:
        json.dump(dataset, f, indent=2)
    
    print(f"✓ Generated {len(dataset)} examples")
    print(f"✓ Saved to {output_path}")
    
    # Print statistics
    bug_types = {}
    for example in dataset:
        # Categorize by explanation keywords
        explanation = example["explanation"].lower()
        if "index" in explanation:
            bug_type = "IndexError"
        elif "key" in explanation:
            bug_type = "KeyError"
        elif "zero" in explanation or "division" in explanation:
            bug_type = "ZeroDivisionError"
        elif "type" in explanation:
            bug_type = "TypeError"
        elif "attribute" in explanation:
            bug_type = "AttributeError"
        elif "name" in explanation and "variable" in explanation:
            bug_type = "NameError"
        elif "value" in explanation and "convert" in explanation:
            bug_type = "ValueError"
        elif "logic" in explanation:
            bug_type = "LogicError"
        elif "off-by-one" in explanation:
            bug_type = "OffByOneError"
        elif "mutable" in explanation:
            bug_type = "MutableDefaultArg"
        else:
            bug_type = "Other"
        
        bug_types[bug_type] = bug_types.get(bug_type, 0) + 1
    
    print("\nDataset Statistics:")
    for bug_type, count in sorted(bug_types.items()):
        print(f"  {bug_type}: {count} examples")

if __name__ == "__main__":
    main()

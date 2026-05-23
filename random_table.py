"""
Random Table Roller

Allows you to choose a random result from a table defined in a json file.
Tables primarily have a name, a dice string, and a list of entries with numbers and results. 
The result is chosen based on the dice roll. If that entry's result is a reference to another table, 
that table is processed in the same way. If it's a reference to a custom function, 
that function is called and its return value is used as the result.

For more information on the format of the json files, see the readme.

Usage:
    CLI:
        python random_table.py --arg value

    Import:
        from random_table import RandomTable

        random_table = RandomTable(table_filenames, custom_functions)
        results = random_table.run(default_table, count)

Author: SOUP
"""

import argparse
import pathlib
import json
import re
import random
import operator

ops = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.floordiv,
}

parser = argparse.ArgumentParser(
    prog="RandomTables",
    description="Generates a number of random results given a table filename.",
)
parser.add_argument("-c", "--count", nargs="?", default=1, type=int, help="The number of results to generate.")
parser.add_argument("-f", "--files", nargs="+", type=pathlib.Path, help="The files describing the random tables you'd like to use.")
parser.add_argument("-t", "--table", nargs="?", default=None, type=ascii, help="The name of the table to roll the random result on. If no table is given the first table in the first json file is used.")

class RandomTable():
    """
    A class for generating random results from tables defined in JSON files.

    This class allows you to roll dice, process tables, and call custom functions
    based on the results of the dice rolls.

    Attributes:
        tables (list): A list of tables loaded from JSON files.
        custom_functions (dict): A dictionary of custom functions that can be called from tables.

    Example:
        random_table = RandomTable(["table1.json", "table2.json"], {"generate_name": generate_name})
        results = random_table.run("table1", 1)

    In your table1.json, you could have an entry like:
    [
        {
            "name": "Pirate names",
            "dice": "1d6",
            "table": [
            {
                "number": 1,
                "result": { "type": "function", "value": "generate_name" }
            },
            {
                "number": 2,
                "result": { "type": "string", "value": "Jason Pirate" }
            },
            {
                "number": 3,
                "result": { "type": "string", "value": "Jack LegallyDistinctLastname" }
            },
            { "number": 4, "result": { "type": "string", "value": "Bob MadeSumRum" } },
            {
                "number": 5,
                "result": { "type": "string", "value": "Soup Setting" }
            },
            {
                "number": 6,
                "result": { "type": "table", "value": "Historical Pirates" }
            }
            ]
        },
        {
            "name": "Historical Pirates",
            "dice": "1d4",
            "table": [
                { "number": 1, "result": { "type": "string", "value": "Blackbeard" } },
                { "number": 2, "result": { "type": "string", "value": "Calico Jack" } },
                { "number": 3, "result": { "type": "string", "value": "Anne Bonny" } },
                { "number": 4, "result": { "type": "string", "value": "Charles Vane" } }
            ]
        }
    ]

    """
    def __init__(self, table_filenames, custom_functions=None):
        self.custom_functions = custom_functions
        self.table_filenames = table_filenames
        self.tables = []

    def roll_dice(self, count, sides):
        """
        Rolls <count> dice with <sides> sides each and returns the total.

        Args:
            count (int): The number of dice to roll.
            sides (int): The number of sides on each die.

        Returns:
            int: The total of all dice rolls.
        """
        return sum(random.randint(1, sides) for _ in range(count))

    def random_value(self, s):
        """
        Calculates a random value based on a dice notation string.

        The string can contain multiple dice expressions and arithmetic operations.

        Example:
            "2d6 + 1d4 - 3" would roll two six-sided dice, one four-sided die, and then subtract three from the total.

        Args:
            s (str): A string representing the dice notation.

        Returns:
            int: The result of the dice rolls and arithmetic operations.
        """
        value = 0
        dice_data_a = re.findall(r"^\s*((\d+)\s*d\s*(\d+))|^\s*(\d+)\s*(?!d)", s)[0] # The first set of dice data before any opperators
        dice_data_b = re.findall(r"((\+|-|\*|\/)\s*(\d+)\s*d\s*(\d+))|(\+|-|\*|\/)\s*(\d+)\s*(?!d)", s) # The second set of dice data including opperators
        # Process a data
        if dice_data_a[3]:
            value += int(dice_data_a[3])
        else:
            value += self.roll_dice(int(dice_data_a[1]), int(dice_data_a[2]))

        # Process b data
        for datum in dice_data_b:
            if datum[5]:
                value = ops[datum[4]](value, int(datum[5]))
            else:
                value = ops[datum[1]](value, self.roll_dice(int(datum[2]), int(datum[3])))
        return value

    def get_table(self, table_name):
        """
        Retrieves a table by its name if it exists.

        Args:
            table_name (str): The name of the table to retrieve.

        Returns:
            dict: The table with the specified name, or None if not found.
        """
        return next((table for table in self.tables if table["name"] == table_name), None)

    def process_table(self, table):
        """
        Processes a table and returns a random result based on its dice notation.

        Args:
            table (dict): The table to process.

        Returns:
            string | int | None: The resulting value from the table.
        """
        # Roll the Dice
        roll = self.random_value(table["dice"])

        # Find result
        result_entry = next((entry for entry in table["table"] if entry["number"] == roll), None)["result"]

        if result_entry["type"] == "table":
            return self.process_table(self.get_table(result_entry["value"]))
        if result_entry["type"] == "function":
            return self.custom_functions[result_entry["value"]]() if self.custom_functions and result_entry["value"] in self.custom_functions else None

        return result_entry

    def run(self, default_table=None, count=1):
        """
        Runs the random table roller, generating a specified number of results from a default table.

        Args:
            default_table (str): The name of the table to roll against.
            count (int): The number of results to generate. Roll on the table <count> times.

        Returns:
            list: A list of results generated from the table.
        """
        # Import Table Data
        for filename in self.table_filenames:
            with open(filename, encoding="utf-8") as f:
                self.tables += json.load(f)

        results = []

        # Generate Random Result
        for _ in range(count):
            # Find First Table
            current_table = self.get_table(default_table)
            if not current_table:
                current_table = self.tables[0]

            random_result = self.process_table(current_table)

            results.append(random_result)

        return results

if __name__ == "__main__":
    args = parser.parse_args()
    random_table = RandomTable(args.files)
    for result in random_table.run(args.table, args.count):
        print(result["value"])

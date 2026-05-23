# Random Tables

Just a heads up, I wrote this in an hour or two, and I've done next to no error handling. If you try to break things, they will break. Good input = Good output... probably.

## How to Run The Program

There are two modes for running Random Tables, cli and import

You can use `python random_table.py -h` for a list of command line options

Or, you can look at the docstring for the RandomTable class in random_table.py for information on how to integrate this code into your projects.

## Defining Random Tables

Tables are defined in json files. You can call these files whatever you want, but the structure for each must be the same. Each json file MUST be a list of table objects, even if you are only defining one table.

Table files take the following format:

`[
  {
    "name": "table 1",
    "dice": "1d4",
    "table": [
      {
        "number": 1,
        "result": { "type": "table", "value": "table 2" }
      },
      {
        "number": 2,
        "result": { "type": "string", "value": "Harold" }
      },
      {
        "number": 3,
        "result": { "type": "string", "value": "Sal" }
      },
      { "number": 4, "result": { "type": "string", "value": "Zach" } },
    ]
  },
  {
    "name": "table 2",
    "dice": "1d2",
    "table": [
      { "number": 1, "result": { "type": "string", "value": "Bob" } },
      {
        "number": 2,
        "result": { "type": "string", "value": "Jim" }
      }
    ]
  }
]`

_Note that the result of one table can run another table. For more info on that, read the Types of Results section_

### Dice

Tables can roll any number dice(up to the integer limit probably and not negative) of any side count(again integer limit, non negative) and can apply constants and operators(+-\*/) in any combination. You do this by setting a string in the "dice" field at the top level of a table definition. The parsing on dice strings is robust, but I recommend something along these lines: `"2d6 + 3d8 - 2"`, `"1d6 + 1"`, `"4d5"`, `"2"`(This one just rolls a 2. Its pretty cool)

### Types of Results

#### string (A string representing the final rolled value)

This is the value that actually gets returned from a run. _If none of your tables return a string, the program will loop forever and you will be sad._

#### table (A string pointing to the name of another table to roll on; Used for sequencing table rolls)

This is still a string, but the program will attempt to roll on another table with the value defined in this result. _If that table doesn't exist, I don't know what will happen. I didn't test this case because I dont intend on making that mistake._

#### function (A string that is the name of a function to run given some parameter)

_import only_
If you import the RandomTable program, you have the ability to define a dictionary of functions that your tables can run as a result. Those functions should probably return a string unless you found a usecase I dont know about.

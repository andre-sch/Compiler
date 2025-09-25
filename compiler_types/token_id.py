from enum import Enum

class Token_id(Enum):
  INT_CONST = 1
  BOOLEAN_CONST = 2
  TYPE = 3
  IDENTIFIER = 4
  # Operators
  PLUS = 5
  MINUS = 6
  STAR = 7
  EQUAL = 8
  NOT_EQUAL = 9
  LESS_THAN = 10
  LESS_THAN_OR_EQUAL = 11
  GREATER_THAN = 12
  GREATER_THAN_OR_EQUAL = 13
  ASSIGN = 14
  LEFT_PARENTHESIS = 15
  RIGHT_PARENTHESIS = 16
  DOT = 17
  COMMA = 18
  SEMICOLON = 19
  COLON = 20
  # Reserved words
  PROGRAM = 21
  VAR = 22
  PROCEDURE = 23
  FUNCTION = 24
  BEGIN = 25
  END = 26
  FALSE = 27
  TRUE = 28
  IF = 29
  THEN = 30
  ELSE = 31
  WHILE = 32
  DO = 33
  READ = 34
  WRITE = 35
  AND = 36
  OR = 37
  NOT = 38
  DIV = 39
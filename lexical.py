"""

What is the interface?

Lexical_analyzer
  constructor(text: str)
  has_next(): bool
  next_token(): <value, id>

id/token: classification, ex. <id>, <op>
value/lexema: char sequence

What are the pascal tokens?

# Operators

  ## Arithmetic
  + | - | * | div

  ## Logical
  and | or | not

  ## Relational
  = | <> | < | <= | >, >=

# Delimiters & Special Symbols
  ( | ) | , | ; | . | : | :=

# Literals
  integer: 0 | 123 | 42
  Boolean: true | false


# Reserved words
  program, var, procedure, function, begin, end, false, true, if, then, else, while, do, read, write, and, or, not, div, integer, boolean

# Identifiers
  must start with a letter
  and is followed by letters, digits and underscore

---

TOKENS:
x: <IDENTIFIER>
25: <INT_CONST>
true, false: <BOOLEAN_CONST>

"+": <PLUS>
"-": <MINUS>
"*": <STAR>
"/": <SLASH>

"=": <EQUAL>
"<>": <NOT_EQUAL>
"<": <LESS_THAN>
"<=": <LESS_THAN_OR_EQUAL>
">": <GREATER_THAN>
">=": <GREATER_THAN_OR_EQUAL>
":=": <ASSIGN>

"(": <LEFT_PARENTHESIS>
")": <RIGHT_PARENTHESIS>
"[": <LEFT_BRACKET>
"]": <RIGHT_BRACKET>
";": <SEMICOLON>
":": <COLON>

*Each keyword have a corresponding token (uppercase)

"""

import re
from compiler_types.token import Token
from compiler_types.token_id import Token_id
from compiler_types.token_mapping import token_mapping

boolean_values = ["true", "false"]
types = ["integer", "boolean"]
reserved_words = ["program", "var", "procedure", "function", "begin", "end", "false", "true", "if", "then", "else", "while", "do", "read", "write", "and", "or", "not", "div", "integer", "boolean"]
special_symbols = ["+", "-", "*", "=", "<", "<", ">", "(", ")", ".", ",", ";", ":"]
two_char_operators = ["<>", "<=", ">=", ":="]

char = re.compile(r"[a-zA-Z]")
word = re.compile(r"\w")
digit = re.compile(r"\d")

class Lexical_analyzer():
  def __init__(self, text: str):
    self.text = text
    self.index = 0
    self.row = 0
    self.column = 0

  def _reached_eof(self) -> bool:
    return self.index >= len(self.text)

  def parse(self) -> list[Token]:
    tokens: list[Token] = []
    
    while self.has_next():
      tokens.append(self.next_token())
    
    return tokens

  def has_next(self) -> bool:
    while (
      not self._reached_eof() and
      (self.text[self.index] == " " or self.text[self.index] == "\n")
    ):
      if self.text[self.index] == "\n":
        self.row += 1
        self.column = 0
      else:
        self.column += 1
      self.index += 1

    return not self._reached_eof()

  def next_token(self) -> Token:
    if not self.has_next():
      raise Exception("Unexpected end of file")

    token = Token()
    token.row = self.row
    token.column = self.column

    token.value = self.text[self.index]
    self.index += 1
    self.column += 1

    if (re.match(digit, token.value)):
      while not self._reached_eof() and re.match(digit, self.text[self.index]):
        token.value += self.text[self.index]
        self.index += 1
        self.column += 1

      token.id = Token_id.INT_CONST

    elif token.value in special_symbols:
      if (
        not self._reached_eof() and
        token.value + self.text[self.index] in two_char_operators
      ):
        token.value += self.text[self.index]
        self.index += 1
        self.column += 1
    
      token.id = token_mapping[token.value]

    elif re.match(char, token.value):
      while not self._reached_eof() and re.match(word, self.text[self.index]):
        token.value += self.text[self.index]
        self.index += 1
        self.column += 1

      if token.value in types: token.id = Token_id.TYPE
      elif token.value in boolean_values: token.id = Token_id.BOOLEAN_CONST
      elif token.value in reserved_words: token.id = token_mapping[token.value]
      else: token.id = Token_id.IDENTIFIER

    else: raise Exception(f"Unexpected character [{token.value}] at row {token.row} and column {token.column}")

    return token

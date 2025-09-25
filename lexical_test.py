from lexical import Lexical_analyzer
from compiler_types.token_id import Token_id

def get_token_id(sequence: str):
  return Lexical_analyzer(sequence).next_token().id

def test_integer_constants():
  assert get_token_id("123") == Token_id.INT_CONST
  assert get_token_id("+123") == Token_id.PLUS
  assert get_token_id("-123") == Token_id.MINUS

def test_boolean_constants():
  assert get_token_id("true") == Token_id.BOOLEAN_CONST
  assert get_token_id("false") == Token_id.BOOLEAN_CONST

def test_identifiers():
  assert get_token_id("x") == Token_id.IDENTIFIER
  assert get_token_id("abc") == Token_id.IDENTIFIER
  assert get_token_id("test_123") == Token_id.IDENTIFIER

def test_operators():
  assert get_token_id("+") == Token_id.PLUS
  assert get_token_id("-") == Token_id.MINUS
  assert get_token_id("*") == Token_id.STAR
  assert get_token_id("=") == Token_id.EQUAL
  assert get_token_id("<>") == Token_id.NOT_EQUAL
  assert get_token_id("<") == Token_id.LESS_THAN
  assert get_token_id("<=") == Token_id.LESS_THAN_OR_EQUAL
  assert get_token_id(">") == Token_id.GREATER_THAN
  assert get_token_id(">=") == Token_id.GREATER_THAN_OR_EQUAL

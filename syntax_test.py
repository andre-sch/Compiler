from pytest import raises
from lexical import Lexical_analyzer
from syntax import Syntax_analyzer, Syntax_node, Complex_expression
from compiler_types.syntax_node_id import Syntax_node_id as id

def assert_equal_abs(a: Syntax_node, b: Syntax_node):
  assert a.to_dict() == b.to_dict()

def parse_math(expression: str) -> Syntax_node:
  tokens = Lexical_analyzer(expression).parse()
  return Complex_expression().interpret(tokens)

def parse_program(path: str) -> Syntax_node:
  with open(path, "r", encoding="utf-8") as file:
    text = file.read()

    tokens = Lexical_analyzer(text).parse()
    return Syntax_analyzer().parse(tokens)

def test_math_expressions():
  assert type(parse_math("-7 + 5")) == Syntax_node
  assert type(parse_math("(7 - -2) div 3")) == Syntax_node
  assert type(parse_math("fib(3) + fib(2)")) == Syntax_node
  assert type(parse_math("fib((2 + 3)) * (fib(1) - 4)")) == Syntax_node

  assert type(parse_math("(8 + 4) >= 3")) == Syntax_node
  assert type(parse_math("(7 - -2) + 3 = 3")) == Syntax_node
  assert type(parse_math("(7 >= 2) or 3 = 3")) == Syntax_node
  assert type(parse_math("(fib(3) + 2) >= fib(4)")) == Syntax_node

  with raises(Exception): parse_math("5 +")
  with raises(Exception): parse_math("* 7")
  with raises(Exception): parse_math("-")
  with raises(Exception): parse_math("5 ++ 3")
  with raises(Exception): parse_math("a + * b")
  with raises(Exception): parse_math("7 8")

  with raises(Exception): parse_math("=")
  with raises(Exception): parse_math("5 <")
  with raises(Exception): parse_math("(8 + 4) >= 3 5")
  with raises(Exception): parse_math("(8 + 4) >= <> 5")
  with raises(Exception): parse_math("(8 + 4) >= 3 > 5")

def test_arithmetic():
  assert_equal_abs(
    parse_program("programs/arithmetic.txt"),
    Syntax_node(
      id = id.PROGRAM,
      children = [
        Syntax_node(id = id.IDENTIFIER, value = "test_arithmetic"),
        Syntax_node(
          id = id.PROGRAM_BLOCK,
          children = [
            Syntax_node(
              id = id.VAR_SECTION,
              children = [
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(
                      id = id.IDENTIFIER_LIST,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "a"),
                        Syntax_node(id = id.IDENTIFIER, value = "b"),
                        Syntax_node(id = id.IDENTIFIER, value = "c")
                      ]
                    ),
                    Syntax_node(id = id.TYPE, value = "integer")
                  ]
                ),
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "flag"),
                    Syntax_node(id = id.TYPE, value = "boolean")
                  ]
                )
              ]
            ),
            Syntax_node(
              id = id.COMPOSITE_COMMAND,
              children = [
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "a"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.INT_CONST, value = "10")]
                )]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "b"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.INT_CONST, value = "5")]
                )]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "c"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "a"),
                        Syntax_node(id.ARITHMETIC_OPERATOR, value = "+"),
                        Syntax_node(
                          id.TERM,
                          children = [
                            Syntax_node(id = id.IDENTIFIER, value = "b"),
                            Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "*"),
                            Syntax_node(id = id.INT_CONST, value = "2")
                          ]
                )])]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "flag"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [
                        Syntax_node(
                          id = id.COMPLEX_EXPRESSION,
                          children = [
                            Syntax_node(
                              id = id.SIMPLE_EXPRESSION,
                              children = [Syntax_node(id = id.IDENTIFIER, value = "c")]
),
                            Syntax_node(
                              id = id.RELATIONAL_OPERATOR,
                              value = ">"
                            ),
                            Syntax_node(
                              id = id.SIMPLE_EXPRESSION,
                              children = [Syntax_node(id = id.INT_CONST, value = "15")]
                )])])]),
                Syntax_node(
                  id = id.CONDITIONAL,
                  children = [
                    Syntax_node(
                      id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.IDENTIFIER, value = "flag")]
                    ),
                    Syntax_node(
                      id = id.WRITE,
                      children = [
                        Syntax_node(
                          id = id.SIMPLE_EXPRESSION,
                          children = [Syntax_node(id = id.INT_CONST, value = "1")]
                    )]),
                    Syntax_node(
                      id = id.WRITE,
                      children = [
                        Syntax_node(
                          id = id.SIMPLE_EXPRESSION,
                          children = [Syntax_node(id = id.INT_CONST, value = "0")]
  )])])])])]))

def test_loop():
  assert_equal_abs(
    parse_program("programs/loop.txt"),
    Syntax_node(
      id = id.PROGRAM,
      children = [
        Syntax_node(id = id.IDENTIFIER, value = "test_loop"),
        Syntax_node(
          id = id.PROGRAM_BLOCK,
          children = [
            Syntax_node(
              id = id.VAR_SECTION,
              children = [
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(
                      id = id.IDENTIFIER_LIST,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "i"),
                        Syntax_node(id = id.IDENTIFIER, value = "sum"),
                    ]),
                    Syntax_node(id = id.TYPE, value = "integer")
                ]),
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "done"),
                    Syntax_node(id = id.TYPE, value = "boolean")
            ])]),
            Syntax_node(
              id = id.COMPOSITE_COMMAND,
              children = [
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "i"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.INT_CONST, value = "1")]
                )]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "sum"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.INT_CONST, value = "0")]
                )]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "done"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.BOOLEAN_CONST, value = "false")]
                )]),
                Syntax_node(
                  id = id.LOOP,
                  children = [
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [
                        Syntax_node(
                          id = id.FACTOR,
                          children = [
                            Syntax_node(id = id.LOGIC_OPERATOR, value = "not"),
                            Syntax_node(id = id.IDENTIFIER, value = "done")
                    ])]),
                    Syntax_node(
                      id = id.COMPOSITE_COMMAND,
                      children = [
                        Syntax_node(
                          id = id.ATTRIBUTION,
                          children = [
                            Syntax_node(id = id.IDENTIFIER, value = "sum"),
                            Syntax_node(
                              id = id.SIMPLE_EXPRESSION,
                              children = [
                                Syntax_node(id = id.IDENTIFIER, value = "sum"),
                                Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "+"),
                                Syntax_node(id = id.IDENTIFIER, value = "i")
                        ])]),
                        Syntax_node(
                          id = id.ATTRIBUTION,
                          children = [
                            Syntax_node(id = id.IDENTIFIER, value = "i"),
                            Syntax_node(
                              id = id.SIMPLE_EXPRESSION,
                              children = [
                                Syntax_node(id = id.IDENTIFIER, value = "i"),
                                Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "+"),
                                Syntax_node(id = id.INT_CONST, value = "1")
                        ])]),
                        Syntax_node(
                          id = id.CONDITIONAL,
                          children = [
                            Syntax_node(
                              id = id.COMPLEX_EXPRESSION,
                              children = [
                                Syntax_node(
                                  id = id.SIMPLE_EXPRESSION,
                                  children = [Syntax_node(id = id.IDENTIFIER, value = "i")]
                                ),
                                Syntax_node(
                                  id = id.RELATIONAL_OPERATOR,
                                  value = ">"
                                ),
                                Syntax_node(
                                  id = id.SIMPLE_EXPRESSION,
                                  children = [Syntax_node(id = id.INT_CONST, value = "5")]
                            )]),
                            Syntax_node(
                              id = id.COMPOSITE_COMMAND,
                              children = [
                                Syntax_node(
                                  id = id.WRITE,
                                  children = [
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [Syntax_node(id = id.IDENTIFIER, value = "sum")]
                                )]),
                                Syntax_node(
                                  id = id.ATTRIBUTION,
                                  children = [
                                    Syntax_node(id = id.IDENTIFIER, value = "done"),
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [Syntax_node(id = id.BOOLEAN_CONST, value = "true")
  ])])])])])])])])]))

def test_square():
  assert_equal_abs(
    parse_program("programs/square.txt"),
    Syntax_node(
      id = id.PROGRAM,
      children = [
        Syntax_node(id = id.IDENTIFIER, value = "test_square"),
        Syntax_node(
          id = id.PROGRAM_BLOCK,
          children = [
            Syntax_node(
              id = id.VAR_SECTION,
              children = [
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(
                      id = id.IDENTIFIER_LIST,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "n"),
                        Syntax_node(id = id.IDENTIFIER, value = "result")
                    ]),
                    Syntax_node(id = id.TYPE, value = "integer")
                ]),
                Syntax_node(
                  id = id.VAR_DECLARATION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "positive"),
                    Syntax_node(id = id.TYPE, value = "boolean")
            ])]),
            Syntax_node(
              id = id.SUBROUTINE_SECTION,
              children = [
                Syntax_node(
                  id = id.FUNCTION_DECLARATION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "Square"),
                    Syntax_node(
                      id = id.PARAMETER,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "x"),
                        Syntax_node(id = id.TYPE, value = "integer")
                    ]),
                    Syntax_node(id = id.TYPE, value = "integer"),
                    Syntax_node(
                      id = id.SUBROUTINE_BLOCK,
                      children = [
                        Syntax_node(
                          id = id.COMPOSITE_COMMAND,
                          children = [
                            Syntax_node(
                              id = id.ATTRIBUTION,
                              children = [
                                Syntax_node(id = id.IDENTIFIER, value = "Square"),
                                Syntax_node(
                                  id = id.SIMPLE_EXPRESSION,
                                  children = [
                                    Syntax_node(
                                      id = id.TERM,
                                      children = [
                                        Syntax_node(id = id.IDENTIFIER, value = "x"),
                                        Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "*"),
                                        Syntax_node(id = id.IDENTIFIER, value = "x")
            ])])])])])])]),
            Syntax_node(
              id = id.COMPOSITE_COMMAND,
              children = [
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "n"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [
                        Syntax_node(
                          id = id.FACTOR,
                          children = [
                            Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "-"),
                            Syntax_node(id = id.INT_CONST, value = "3")
                ])])]),
                Syntax_node(
                  id = id.ATTRIBUTION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "result"),
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [
                        Syntax_node(
                          id = id.INVOCATION,
                          children = [
                            Syntax_node(id = id.IDENTIFIER, value = "Square"),
                            Syntax_node(
                              id = id.SIMPLE_EXPRESSION,
                              children = [Syntax_node(id = id.IDENTIFIER, value = "n")]
                )])])]),
                Syntax_node(
                  id = id.WRITE,
                  children = [
                    Syntax_node(
                      id = id.SIMPLE_EXPRESSION,
                      children = [Syntax_node(id = id.IDENTIFIER, value = "result")]
  )])])])]))

def test_fib():
  assert_equal_abs(
    parse_program("programs/fib.txt"),
    Syntax_node(
      id = id.PROGRAM,
      children = [
        Syntax_node(id = id.IDENTIFIER, value = "test_fib"),
        Syntax_node(
          id = id.PROGRAM_BLOCK,
          children = [
            Syntax_node(
              id = id.SUBROUTINE_SECTION,
              children = [
                Syntax_node(
                  id = id.FUNCTION_DECLARATION,
                  children = [
                    Syntax_node(id = id.IDENTIFIER, value = "fib"),
                    Syntax_node(
                      id = id.PARAMETER,
                      children = [
                        Syntax_node(id = id.IDENTIFIER, value = "n"),
                        Syntax_node(id = id.TYPE, value = "integer")
                    ]),
                    Syntax_node(id = id.TYPE, value = "integer"),
                    Syntax_node(
                      id = id.SUBROUTINE_BLOCK,
                      children = [
                        Syntax_node(
                          id = id.COMPOSITE_COMMAND,
                          children = [
                            Syntax_node(
                              id = id.CONDITIONAL,
                              children = [
                                Syntax_node(
                                  id = id.COMPLEX_EXPRESSION,
                                  children = [
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [Syntax_node(id = id.IDENTIFIER, value = "n")]
                                    ),
                                    Syntax_node(
                                      id = id.RELATIONAL_OPERATOR,
                                      value = "<="
                                    ),
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [Syntax_node(id = id.INT_CONST, value = "1")]
                                )]),
                                Syntax_node(
                                  id = id.ATTRIBUTION,
                                  children = [
                                    Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [Syntax_node(id = id.IDENTIFIER, value = "n")]
                                )]),
                                Syntax_node(
                                  id = id.ATTRIBUTION,
                                  children = [
                                    Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                    Syntax_node(
                                      id = id.SIMPLE_EXPRESSION,
                                      children = [
                                        Syntax_node(
                                          id = id.INVOCATION,
                                          children = [
                                            Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                            Syntax_node(
                                              id = id.SIMPLE_EXPRESSION,
                                              children = [
                                                Syntax_node(id = id.IDENTIFIER, value = "n"),
                                                Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "-"),
                                                Syntax_node(id = id.INT_CONST, value = "1")
                                        ])]),
                                        Syntax_node(
                                          id = id.ARITHMETIC_OPERATOR,
                                          value = "+"
                                        ),
                                        Syntax_node(
                                          id = id.INVOCATION,
                                          children = [
                                            Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                            Syntax_node(
                                              id = id.SIMPLE_EXPRESSION,
                                              children = [
                                                Syntax_node(id = id.IDENTIFIER, value = "n"),
                                                Syntax_node(id = id.ARITHMETIC_OPERATOR, value = "-"),
                                                Syntax_node(id = id.INT_CONST, value = "2")
            ])])])])])])])])]),
            Syntax_node(
              id = id.COMPOSITE_COMMAND,
              children = [
                Syntax_node(
                  id = id.WRITE,
                  children = [
                    Syntax_node(
                      id = id.EXPRESSION_LIST,
                      children = [
                        Syntax_node(
                          id = id.SIMPLE_EXPRESSION,
                          children = [
                            Syntax_node(
                              id = id.INVOCATION,
                              children = [
                                Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                Syntax_node(
                                  id = id.SIMPLE_EXPRESSION,
                                  children = [Syntax_node(id = id.INT_CONST, value = "3")]
                        )])]),
                        Syntax_node(
                          id = id.SIMPLE_EXPRESSION,
                          children = [
                            Syntax_node(
                              id = id.INVOCATION,
                              children = [
                                Syntax_node(id = id.IDENTIFIER, value = "fib"),
                                Syntax_node(
                                  id = id.SIMPLE_EXPRESSION,
                                  children = [Syntax_node(id = id.INT_CONST, value = "7")]
  )])])])])])])]))

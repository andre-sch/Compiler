"""
Interpreter pattern
one class for each grammar rule

obj.: produce an abstract syntax tree (AST)
"""

from abc import ABC, abstractmethod
from compiler_types.syntax_node import Syntax_node
from compiler_types.syntax_node_id import Syntax_node_id
from lexical import Token, Token_id

def row_of(token: Token) -> str:
  return f"row {token.row + 1}"

def position_of(token: Token) -> str:
  return f"row {token.row + 1} and column {token.column + 1}"

def next_position_of(token: Token) -> str:
  return f"row {token.row + 1} and column {token.column + len(token.value) + 1}"

def end_of_nested_structure(
  tokens: list[Token],
  opening_token_id: Token_id,
  closing_token_id: Token_id
) -> int:
  delimiters_stack: list[Token] = [tokens[0]]
  index = 1
  for token in tokens[index:]:
    if token.id == opening_token_id:
      delimiters_stack.append(token)
    
    elif token.id == closing_token_id:
      try: delimiters_stack.pop()
      except: raise Exception(f"Closing token without corresponding opening token at {position_of(token)}")

    index += 1
    if len(delimiters_stack) == 0: break

  if len(delimiters_stack) != 0:
    raise Exception(f"Closing token is missing for {position_of(delimiters_stack[-1])}")
  
  return index-1

class Syntax_analyzer():
  def parse(self, tokens: list[Token]) -> Syntax_node:
    return Program_expression().interpret(tokens)

class Expression(ABC):
  @abstractmethod
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    pass

class Program_expression(Expression):
  # <program> ::= "program" <identifier> ";" <program_block> "."

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    program = tokens[0] if len(tokens) > 0 else None
    identifier = tokens[1] if len(tokens) > 1 else None
    semicolon = tokens[2] if len(tokens) > 2 else None
    block = tokens[3:-1] if len(tokens) > 3 else None
    dot = tokens[-1] if len(tokens) > 0 else None

    if program is None or program.id != Token_id.PROGRAM:
      raise Exception("Keyword [program] is missing at beginning of program")
    
    if identifier is None or identifier.id != Token_id.IDENTIFIER:
      raise Exception("Program name is missing")
    
    if semicolon is None or semicolon.id != Token_id.SEMICOLON:
      raise Exception("Semicolon is missing right after the program name")
    
    if dot is None or dot.id != Token_id.DOT:
      raise Exception("Dot token is missing at end of program")

    return Syntax_node(
      id = Syntax_node_id.PROGRAM,
      children = [
        Identifier_expression().interpret([identifier]),
        Program_block().interpret(block)
      ]
    )

class Program_block(Expression):
  # <program_block> ::= [<var_declaration_section>] [<subroutine_declaration_section>] <composite_command>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    var_declaration_tree: Syntax_node | None = None
    subroutine_tree: Syntax_node | None = None
    command_tree: Syntax_node | None = None

    index = 0
    var_declaration_tokens: list[Token] = []
    if tokens[index].id == Token_id.VAR:
      for token in tokens[index:]:
        if (
          token.id == Token_id.FUNCTION or
          token.id == Token_id.PROCEDURE or
          token.id == Token_id.BEGIN
        ):
          break
        var_declaration_tokens.append(token)
        index += 1
      var_declaration_tree = Variable_declaration_section().interpret(var_declaration_tokens)

    subroutine_tokens: list[Token] = []
    while (
      index < len(tokens) and
      tokens[index].id == Token_id.FUNCTION or
      tokens[index].id == Token_id.PROCEDURE
    ):
      for token in tokens[index:]:
        if token.id == Token_id.BEGIN:
          break

        subroutine_tokens.append(token)
        index += 1

      start_index = index
      end_index = start_index + end_of_nested_structure(
        tokens[start_index:],
        Token_id.BEGIN,
        Token_id.END
      )

      subroutine_tokens += tokens[start_index:end_index+1]
      index = end_index + 1

      if index < len(tokens) and tokens[index].id == Token_id.SEMICOLON:
        subroutine_tokens.append(tokens[index])
        index += 1
      else:
        at_position = f"at {position_of(tokens[index])}" if index < len(tokens) else "right after the end of function"
        raise Exception(f"Expected [;] {at_position}")

    if len(subroutine_tokens) > 0:
      subroutine_tree = Subroutine_declaration_section().interpret(subroutine_tokens)

    if index >= len(tokens):
      raise Exception(f"Expected at least one command for the program")
    elif tokens[index].id != Token_id.BEGIN:
      raise Exception(f"Expected [begin] keyword at {position_of(tokens[index])}")
    else:
      start_index = index
      end_index = start_index + end_of_nested_structure(
        tokens[start_index:],
        Token_id.BEGIN,
        Token_id.END
      )

      command_tokens = tokens[start_index:end_index+1]

      if len(tokens[end_index+1:]) != 0:
        raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")

      command_tree = Composite_command().interpret(command_tokens)

    return Syntax_node(
      id = Syntax_node_id.PROGRAM_BLOCK,
      children = [node for node in [var_declaration_tree, subroutine_tree, command_tree] if node is not None]
    )

class Variable_declaration_section(Expression):
  # <var_declaration_section> ::= "var" <var_declaration> ";" {<var_declaration> ";"}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    first_token = tokens[0] if len(tokens) > 0 else None

    if first_token is None or first_token.id != Token_id.VAR:
      at_position = f"at {position_of(first_token)}" if first_token is not None else "at beginning of variable declaration section"
      raise Exception(f"Expected [var] keyword at {at_position}")
    
    index = 1
    declaration_tokens: list[Token] = []
    declaration_trees: list[Syntax_node] = []
    while index < len(tokens):
      if tokens[index].id == Token_id.SEMICOLON:
        declaration_trees.append(Variable_declaration().interpret(declaration_tokens))
        declaration_tokens = []
      else:
        declaration_tokens.append(tokens[index])
      index += 1

    if len(declaration_tokens) > 0:
      raise Exception(f"Expected [;] at {row_of(tokens[index-1])}")

    return Syntax_node(
      id = Syntax_node_id.VAR_SECTION,
      children = declaration_trees
    )

class Variable_declaration(Expression):
  # <var_declaration> ::= <identifier_list> ":" <type>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    colon_index = None
    
    for index, token in enumerate(tokens):
      if token.id == Token_id.COLON:
        colon_index = index
        break

    if colon_index is None:
      at_position = f"at {row_of(tokens[0])}" if len(tokens) > 0 else "at variable declaration"
      raise Exception(f"Expected [:] on variable declaration {at_position}")

    return Syntax_node(
      id = Syntax_node_id.VAR_DECLARATION,
      children = [
        Identifier_list().interpret(tokens[:colon_index]),
        Type_expression().interpret(tokens[colon_index+1:])
      ]
    )

class Identifier_list(Expression):
  # <identifier_list> ::= <identifier> {"," <identifier>}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    identifiers: list[Token] = []
    index = 0

    while index < len(tokens):
      if index > 0:
        if tokens[index].id != Token_id.COMMA:
          raise Exception(f"Expected [,] at {position_of(tokens[index])}")
        index += 1

      if index >= len(tokens):
        at_position = f"at {position_of(tokens[index-1])}" if index == len(tokens) else "at beginning of identifier list"
        raise Exception(f"Expected [identifier] {at_position}")
      
      if tokens[index].id != Token_id.IDENTIFIER:
        raise Exception(f"Expected [identifier] {position_of(tokens[index])}")
      
      identifiers.append(tokens[index])
      index += 1

    identifier_nodes = [Identifier_expression().interpret([id]) for id in identifiers]
    if len(identifier_nodes) == 1:
      return identifier_nodes[0]
    else: return Syntax_node(
      id = Syntax_node_id.IDENTIFIER_LIST,
      children = identifier_nodes
    )
  
class Identifier_expression(Expression):
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Variable name is missing")

    if len(tokens) > 1:
      raise Exception(f"Variable name must not be a composite word, found at {position_of(tokens[0])}")

    identifier = tokens[0]
    if identifier.id != Token_id.IDENTIFIER:
      raise Exception(f"Expected [identifier] at {position_of(identifier)}")

    return Syntax_node(
      id = Syntax_node_id.IDENTIFIER,
      value = identifier.value
    )

class Type_expression(Expression):
  # <type> ::=  "boolean" | "integer"
  
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) > 1:
      raise Exception(f"Variable type must not be a composite word, found at {position_of(tokens[0])}")

    if len(tokens) == 0:
      raise Exception("Variable type is missing")

    type = tokens[0]
    if type.id != Token_id.TYPE:
      raise Exception(f"Expected [boolean] or [integer] type at {position_of(type)}")

    return Syntax_node(
      id = Syntax_node_id.TYPE,
      value = type.value
    )

class Subroutine_declaration_section(Expression):
  # <subroutine_declaration_section> ::= {<procedure_declaration> | <function_declaration>}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    index = 0
    subroutines: list[Syntax_node] = []
  
    while (
      tokens[index].id == Token_id.FUNCTION or
      tokens[index].id == Token_id.PROCEDURE
    ):
      current_id = tokens[index].id
      subroutine_tokens: list[Token] = []

      for token in tokens[index:]:
        subroutine_tokens.append(token)
        
        if (
          token.id == Token_id.SEMICOLON and
          tokens[index-1].id == Token_id.END
        ): break
        index += 1

      if index >= len(tokens) or tokens[index].id != Token_id.SEMICOLON:
        at_position = f"at {position_of(tokens[index-1])}" if index == len(tokens) else "at end of subroutine declaration section"
        raise Exception(f"Expected [;] {at_position}")
      
      if tokens[index-1].id != Token_id.END:
        raise Exception(f"Expected [end] keyword at {position_of(tokens[index-1])}")

      if current_id == Token_id.FUNCTION:
        subroutines.append(Function_declaration().interpret(subroutine_tokens))
      else: subroutines.append(Procedure_declaration().interpret(subroutine_tokens))

    return Syntax_node(
      id = Syntax_node_id.SUBROUTINE_SECTION,
      children = subroutines
    )

class Function_declaration(Expression):
  # <function_declaration> ::= "function" <identifier> [<parameters>] : <type> ";" <subroutine_block> ";"
  # <parameters> ::= "(" <parameter_declaration> {";" <parameter_declaration>} ")"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    children: list[Syntax_node] = []

    function = tokens[0] if len(tokens) > 0 else None
    identifier = tokens[1] if len(tokens) > 1 else None

    if function is None or function.id != Token_id.FUNCTION:
      at_position = f"at {position_of(function)}" if function is not None else "at beginning of function declaration"
      raise Exception(f"Expected [function] keyword {at_position}")

    if identifier is None or identifier.id != Token_id.IDENTIFIER:
      at_position = f"at {next_position_of(function)}" if identifier is not None else "at beginning of function declaration"
      raise Exception(f"Function name is missing {at_position}")

    children.append(Identifier_expression().interpret([identifier]))

    colon_or_parenthesis = tokens[2] if len(tokens) > 2 else None

    if colon_or_parenthesis is None:
      raise Exception(f"Expected colon or left parenthesis at {next_position_of(identifier)}")

    index = 2
    if colon_or_parenthesis.id == Token_id.LEFT_PARENTHESIS:
      start_index = index
      end_index = start_index + end_of_nested_structure(
        tokens[index:],
        Token_id.LEFT_PARENTHESIS,
        Token_id.RIGHT_PARENTHESIS
      )

      parameters: list[Token] = tokens[start_index+1:end_index]
      index = end_index+1
      
      parameter_tree = Parameter_list().interpret(parameters)
      children.append(parameter_tree)
    
    if index >= len(tokens) or tokens[index].id != Token_id.COLON:
      at_position = f"at {position_of(tokens[index])}" if index < len(tokens) else "before function return type"
      raise Exception(f"Expected [:] {at_position}")
    index += 1
    
    if index >= len(tokens) or tokens[index].id != Token_id.TYPE:
      at_position = f"at {next_position_of(tokens[index-1])}" if index <= len(tokens) else f"at {row_of(function)}"
      raise Exception(f"Function type is missing {at_position}")
    
    children.append(Type_expression().interpret([tokens[index]]))
    index += 1

    if index >= len(tokens) or tokens[index].id != Token_id.SEMICOLON:
      at_position = f"at {next_position_of(tokens[index-1])}" if index <= len(tokens) else f"at {row_of(function)}"
      raise Exception(f"Expected [;] right after function type, found {at_position}")
    index += 1

    if index == len(tokens):
      raise Exception(f"Function block is missing at {next_position_of(tokens[index-1])}")

    *subroutine_block_tokens, last_token = tokens[index:]

    subroutine_block_tree = Subroutine_block().interpret(subroutine_block_tokens)
    children.append(subroutine_block_tree)

    if last_token.id != Token_id.SEMICOLON:
      raise Exception(f"Expected [;] in the end of function block at {position_of(last_token)}")

    return Syntax_node(
      id = Syntax_node_id.FUNCTION_DECLARATION,
      children = children
    )

class Procedure_declaration(Expression):
  # <procedure_declaration> ::= "procedure" <identifier> [<parameters>] ";" <subroutine_block> ";"
  # <parameters> ::= "(" <parameter_list> ")"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    children: list[Syntax_node] = []

    procedure = tokens[0] if len(tokens) > 0 else None
    identifier = tokens[1] if len(tokens) > 1 else None

    if procedure is None or procedure.id != Token_id.PROCEDURE:
      at_position = f"at {position_of(procedure)}" if procedure is not None else "at beginning of procedure declaration"
      raise Exception(f"Expected [procedure] keyword {at_position}")

    if identifier is None or identifier.id != Token_id.IDENTIFIER:
      at_position = f"at {next_position_of(procedure)}" if identifier is not None else "at beginning of procedure declaration"
      raise Exception(f"Procedure name is missing {at_position}")

    children.append(Identifier_expression().interpret([identifier]))

    semicolon_or_parenthesis = tokens[2] if len(tokens) > 2 else None

    if semicolon_or_parenthesis is None:
      raise Exception(f"Expected a semicolon or left parenthesis at {next_position_of(identifier)}")

    index = 2
    if semicolon_or_parenthesis.id == Token_id.LEFT_PARENTHESIS:
      start_index = index
      end_index = start_index + end_of_nested_structure(
        tokens[index:],
        Token_id.LEFT_PARENTHESIS,
        Token_id.RIGHT_PARENTHESIS
      )

      parameters: list[Token] = tokens[start_index+1:end_index]
      index = end_index+1

      parameter_tree = Parameter_list().interpret(parameters)
      children.append(parameter_tree)
    
    if index >= len(tokens) or tokens[index].id != Token_id.SEMICOLON:
      at_position = f"at {next_position_of(tokens[index-1])}" if index < len(tokens) else f"at {row_of(procedure)}"
      raise Exception(f"Expected [;] {at_position}")
    index += 1

    if index == len(tokens):
      raise Exception(f"Procedure block is missing at {next_position_of(tokens[index-1])}")

    *subroutine_block_tokens, last_token = tokens[index:]

    subroutine_block_tree = Subroutine_block().interpret(subroutine_block_tokens)
    children.append(subroutine_block_tree)

    if last_token.id != Token_id.SEMICOLON:
      raise Exception(f"Expected [;] in the end of procedure block at {position_of(last_token)}")

    return Syntax_node(
      id = Syntax_node_id.PROCEDURE_DECLARATION,
      children = children
    )

class Parameter_list(Expression):
  # <parameter_list> ::= <parameter_declaration> {";" <parameter_declaration>}
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    index = 0
    parameters: list[Syntax_node] = []
    parameter_tokens: list[Token] = []

    while index < len(tokens):
      if tokens[index].id == Token_id.SEMICOLON:
        parameters.append(Parameter_declaration().interpret(parameter_tokens))
        parameter_tokens = []
      else:
        parameter_tokens.append(tokens[index])
      index += 1

    if len(parameter_tokens) == 0:
      raise Exception("Parameter is missing after semicolon")
    
    parameters.append(Parameter_declaration().interpret(parameter_tokens))

    if len(parameters) == 1:
      return parameters[0]
    else: return Syntax_node(
      id = Syntax_node_id.PARAMETER_LIST,
      children = parameters
    )

class Parameter_declaration(Expression):
  # <parameter_declaration> ::= <identifier_list> ":" <type>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: raise Exception("Parameter declaration is empty")
    
    identifier_list: list[Token] = []

    index = 0
    for token in tokens:
      if token.id == Token_id.COLON: break
      else: identifier_list.append(token)
      index += 1

    if index >= len(tokens) or tokens[index].id != Token_id.COLON:
      at_position = f"at {next_position_of(tokens[index-1])}" if index <= len(tokens) else f"at {row_of(tokens[0])}"
      raise Exception(f"Expected [:] before variable type {at_position}")
    index += 1

    type = tokens[index] if index < len(tokens) else None
    if type is None or type.id != Token_id.TYPE:
      at_position = f"at {position_of(type)}" if type is not None else f"at {row_of(tokens[0])}"
      raise Exception(f"Expected variable type {at_position}")
    index += 1

    if len(tokens[index:]) > 0:
      raise Exception(f"Parameter declaration at {row_of(tokens[0])} have more tokens than expected")

    return Syntax_node(
      id = Syntax_node_id.PARAMETER,
      children = [
        Identifier_list().interpret(identifier_list),
        Type_expression().interpret([type])
      ]
    )

class Subroutine_block(Expression):
  # <subroutine_block> ::= [<var_declaration_section>] <composite_command>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: return Syntax_node(id = Syntax_node_id.SUBROUTINE_BLOCK, children = [])

    var_declaration_tree: Syntax_node | None = None
    var_declaration_tokens: list[Token] = []
    index = 0
    if tokens[index].id == Token_id.VAR:
      for token in tokens:
        if token.id == Token_id.BEGIN: break
        else: var_declaration_tokens.append(token)
        index += 1
      var_declaration_tree = Variable_declaration_section().interpret(var_declaration_tokens)

    if index >= len(tokens) or tokens[index].id != Token_id.BEGIN:
      at_position = f"at {position_of(tokens[index])}" if index < len(tokens) else f"at {next_position_of(tokens[index-1])}"
      raise Exception(f"Expected [begin] keyword {at_position}")
    
    composite_command_tree = Composite_command().interpret(tokens[index:])
    
    return Syntax_node(
      id = Syntax_node_id.SUBROUTINE_BLOCK,
      children = [node for node in [var_declaration_tree, composite_command_tree] if node is not None]
    )

class Composite_command(Expression):
  # <composite_command> ::= "begin" <command> {";" <command>} "end"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    begin = tokens[0] if len(tokens) > 0 else None

    if begin is None or begin.id != Token_id.BEGIN:
      at_position = f"at {position_of(begin)}" if begin is not None else "at beginning of composite command"
      raise Exception(f"Expected [begin] keyword {at_position}")
    
    start_index = 0
    end_index = end_of_nested_structure(
      tokens[start_index:],
      Token_id.BEGIN,
      Token_id.END
    )

    block_tokens = tokens[start_index+1:end_index]
    
    if len(tokens[end_index+1:]) != 0:
      raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")

    commands: list[Syntax_node] = []
    command_tokens: list[Token] = []
    index = 0
    while index < len(block_tokens):
      if block_tokens[index].id == Token_id.BEGIN:
        start_index = index
        end_index = start_index + end_of_nested_structure(
          block_tokens[start_index:],
          Token_id.BEGIN,
          Token_id.END
        )

        command_tokens += block_tokens[start_index:end_index+1]
        index = end_index + 1

        if index >= len(block_tokens) or block_tokens[index].id != Token_id.SEMICOLON:
          at_position = f"at {position_of(block_tokens[index])}" if index < len(block_tokens) else f"at {next_position_of(block_tokens[index-1])}"
          raise Exception(f"Expected semicolon {at_position}")

      if block_tokens[index].id == Token_id.SEMICOLON:
        command_tree = Command().interpret(command_tokens)
        commands.append(command_tree)
        command_tokens = []
      else:
        command_tokens.append(block_tokens[index])
      index += 1

    if len(command_tokens) > 0:
      raise Exception(f"Expected semicolon at {next_position_of(command_tokens[-1])}")

    return Syntax_node(
      id = Syntax_node_id.COMPOSITE_COMMAND,
      children = commands
    )

class Command(Expression):
  # <command> ::= <attribution> | <invocation> | <conditional> | <loop> | <read> | <write> | <composite_command>
  
  # <composite_command> ::= "begin" <command> {";" <command>} "end"
  # <conditional> ::= "if" <complex_expression> "then" <command> ["else" <command>]
  # <loop> ::= "while" <complex_expression> "do" <command>
  # <read> ::= "read" "(" <identifier_list> ")"
  # <write> ::= "write" "(" <expression_list> ")"
  # <invocation> ::= <identifier> ["(" <expression_list> ")"]
  # <attribution> ::= <identifier> ":=" <complex_expression>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: raise Exception("Empty command")

    first_token = tokens[0]
    syntax_node: Syntax_node

    if first_token.id == Token_id.BEGIN:
      syntax_node = Composite_command().interpret(tokens)

    elif first_token.id == Token_id.IF:
      syntax_node = Conditional_expression().interpret(tokens)

    elif first_token.id == Token_id.WHILE:
      syntax_node = Loop_expression().interpret(tokens)

    elif first_token.id == Token_id.READ:
      syntax_node = Read_expression().interpret(tokens)

    elif first_token.id == Token_id.WRITE:
      syntax_node = Write_expression().interpret(tokens)

    elif first_token.id == Token_id.IDENTIFIER:
      second_token = tokens[1] if len(tokens) > 1 else None

      if second_token is None or second_token.id == Token_id.LEFT_PARENTHESIS:
        syntax_node = Invocation().interpret(tokens)
      
      elif second_token.id == Token_id.ASSIGN:
        syntax_node = Attribution().interpret(tokens)
      
      else: raise Exception(f"Invalid token [{second_token.value}] at {position_of(second_token)}")

    else: raise Exception(f"Invalid token [{first_token.value}] at {position_of(first_token)}")

    return syntax_node

class Conditional_expression(Expression):
  # <conditional> ::= "if" <complex_expression> "then" <command> ["else" <command>]

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    condition_expression: list[Token] = []

    index = 1
    for token in tokens[index:]:
      if token.id == Token_id.THEN: break
      else: condition_expression.append(token)
      index += 1

    if index >= len(tokens) or tokens[index].id != Token_id.THEN:
      at_position = f"at {position_of(tokens[index])}" if index < len(tokens) else f"at {next_position_of(tokens[index-1])}"
      raise Exception(f"Expected [then] keyword {at_position}")
    index += 1

    then_statement: list[Token] = []
    for token in tokens[index:]:
      if token.id == Token_id.ELSE: break
      else: then_statement.append(token)
      index += 1

    children = [
      Complex_expression().interpret(condition_expression),
      Command().interpret(then_statement),
    ]

    else_statement: list[Token] = []
    if index < len(tokens) and tokens[index].id == Token_id.ELSE:
      else_statement = tokens[index+1:]
      children.append(Command().interpret(else_statement))

    return Syntax_node(
      id = Syntax_node_id.CONDITIONAL,
      children = children
    )

class Loop_expression(Expression):
  # <loop> ::= "while" <complex_expression> "do" <command>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    condition_expression_tokens: list[Token] = []

    index = 1
    for token in tokens[index:]:
      if token.id == Token_id.DO: break
      else: condition_expression_tokens.append(token)
      index += 1

    if index >= len(tokens) or tokens[index].id != Token_id.DO:
      at_position = f"at {position_of(tokens[index])}" if index < len(tokens) else f"at {next_position_of(tokens[index-1])}"
      raise Exception(f"Expected [do] keyword {at_position}")
    index += 1

    return Syntax_node(
      id = Syntax_node_id.LOOP,
      children = [
        Complex_expression().interpret(condition_expression_tokens),
        Command().interpret(tokens[index:])
      ]
    )

class Read_expression(Expression):
  # <read> ::= "read" "(" <identifier_list> ")"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    read = tokens[0] if len(tokens) > 0 else None
    left_parenthesis = tokens[1] if len(tokens) > 1 else None

    if left_parenthesis is None or left_parenthesis.id != Token_id.LEFT_PARENTHESIS:
      raise Exception(f"Expected left parenthesis at {next_position_of(read)}")

    start_index = 1
    end_index = start_index + end_of_nested_structure(
      tokens[start_index:],
      Token_id.LEFT_PARENTHESIS,
      Token_id.RIGHT_PARENTHESIS
    )

    arguments: list[Token] = tokens[start_index+1:end_index]

    if len(tokens[end_index+1:]) != 0:
      raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")

    return Syntax_node(
      id = Syntax_node_id.READ,
      children = [Identifier_list().interpret(arguments)]
    )

class Write_expression(Expression):
  # <write> ::= "write" "(" <expression_list> ")"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    write = tokens[0] if len(tokens) > 0 else None
    left_parenthesis = tokens[1] if len(tokens) > 1 else None

    if left_parenthesis is None or left_parenthesis.id != Token_id.LEFT_PARENTHESIS:
      raise Exception(f"Expected left parenthesis at {next_position_of(write)}")

    start_index = 1
    end_index = start_index + end_of_nested_structure(
      tokens[start_index:],
      Token_id.LEFT_PARENTHESIS,
      Token_id.RIGHT_PARENTHESIS
    )

    arguments: list[Token] = tokens[start_index+1:end_index]

    if len(tokens[end_index+1:]) != 0:
      raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")

    return Syntax_node(
      id = Syntax_node_id.WRITE,
      children = [Expression_list().interpret(arguments)]
    )

class Attribution(Expression):
  # <attribution> ::= <identifier> ":=" <complex_expression>

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    identifier = tokens[0] if len(tokens) > 0 else None
    assign = tokens[1] if len(tokens) > 1 else None

    if assign is None or assign.id != Token_id.ASSIGN:
      raise Exception(f"Expected assign at {next_position_of(identifier)}")

    return Syntax_node(
      id = Syntax_node_id.ATTRIBUTION,
      children = [
        Identifier_expression().interpret([identifier]),
        Complex_expression().interpret(tokens[2:])
      ]
    )

class Invocation(Expression): 
  # <invocation> ::= <identifier> ["(" <expression_list> ")"]

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    identifier = tokens[0] if len(tokens) > 0 else None
    left_parenthesis = tokens[1] if len(tokens) > 1 else None

    if left_parenthesis is None:
      return Syntax_node(
        id = Syntax_node_id.INVOCATION,
        children = [Identifier_expression().interpret([identifier])]
      )
    
    start_index = 1
    end_index = start_index + end_of_nested_structure(
      tokens[start_index:],
      Token_id.LEFT_PARENTHESIS,
      Token_id.RIGHT_PARENTHESIS
    )

    arguments: list[Token] = tokens[start_index+1:end_index]

    if len(tokens[end_index+1:]) != 0:
      raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")

    return Syntax_node(
      id = Syntax_node_id.INVOCATION,
      children = [
        Identifier_expression().interpret([identifier]),
        Expression_list().interpret(arguments)
      ]
    )
    
class Expression_list(Expression):
  # <expression_list> ::= <complex_expression> {"," <complex_expression>}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    complex_expressions: list[Syntax_node] = []

    token_buffer: list[Token] = []
    index = 0
    for token in tokens:
      if token.id == Token_id.COMMA:
        complex_expressions.append(Complex_expression().interpret(token_buffer))
        token_buffer = []
      else:
        token_buffer.append(token)
      index += 1

    if len(token_buffer) == 0:
      raise Exception(f"Missing expression after comma at {position_of(tokens[index-1])}")
    
    complex_expressions.append(Complex_expression().interpret(token_buffer))

    if len(complex_expressions) == 1:
      return complex_expressions[0]
    else: return Syntax_node(
      id = Syntax_node_id.EXPRESSION_LIST,
      children = complex_expressions
    )

class Complex_expression(Expression):
  # <complex_expression> ::= <simple_expression> [<relational_operator> <simple_expression>]

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    index_of_relational_operators: list[int] = []
    parenthesis_stack: list[Token] = []
    for index in range(len(tokens)):
      token = tokens[index]

      if token.id == Token_id.LEFT_PARENTHESIS:
        parenthesis_stack.append(token)

      if token.id == Token_id.RIGHT_PARENTHESIS:
        try: parenthesis_stack.pop()
        except: raise Exception(f"Closing parenthesis without corresponding opening parenthesis at {position_of(token)}")

      if token.id in Relational_operator.list() and len(parenthesis_stack) == 0:
        index_of_relational_operators.append(index)

    if len(index_of_relational_operators) == 0:
      return Simple_expression().interpret(tokens)
    
    if len(index_of_relational_operators) > 1:
      second_operator_token = tokens[index_of_relational_operators[1]]
      raise Exception(f"Unexpected relational operator at {position_of(second_operator_token)}")

    delimiter = index_of_relational_operators[0]
    operator_token = tokens[delimiter]
    operator = Relational_operator().interpret([operator_token])

    if len(tokens[:delimiter]) == 0:
      raise Exception(f"Missing expression before relational operator at {position_of(operator_token)}")

    if len(tokens[delimiter+1:]) == 0:
      raise Exception(f"Missing expression after relational operator at {position_of(operator_token)}")

    left_side = Simple_expression().interpret(tokens[:delimiter])
    right_side = Simple_expression().interpret(tokens[delimiter+1:])

    return Syntax_node(
      id = Syntax_node_id.COMPLEX_EXPRESSION,
      children = [left_side, operator, right_side]
    )

class Relational_operator(Expression):
  # <relational_operator> ::= "=" | "<>" | "<" | "<=" | ">" | ">="

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Missing relational operator")

    if len(tokens) > 1:
      raise Exception(f"Unexpected token [{tokens[1].value}] at {position_of(tokens[1])}")

    return Syntax_node(
      id = Syntax_node_id.RELATIONAL_OPERATOR,
      value = tokens[0].value
    )

  @staticmethod
  def list() -> list[Token_id]:
    return [
      Token_id.EQUAL,
      Token_id.NOT_EQUAL,
      Token_id.LESS_THAN,
      Token_id.LESS_THAN_OR_EQUAL,
      Token_id.GREATER_THAN,
      Token_id.GREATER_THAN_OR_EQUAL
    ]

class Logic_operator(Expression):
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Missing logic operator")

    if len(tokens) > 1:
      raise Exception(f"Unexpected token [{tokens[1].value}] at {position_of(tokens[1])}")

    return Syntax_node(
      id = Syntax_node_id.LOGIC_OPERATOR,
      value = tokens[0].value
    )

  @staticmethod
  def list() -> list[Token_id]:
    return [
      Token_id.NOT,
      Token_id.AND,
      Token_id.OR
    ]

class Arithmetic_operator(Expression):
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Missing arithmetic operator")

    if len(tokens) > 1:
      raise Exception(f"Unexpected token [{tokens[1].value}] at {position_of(tokens[1])}")

    return Syntax_node(
      id = Syntax_node_id.ARITHMETIC_OPERATOR,
      value = tokens[0].value
    )

  @staticmethod
  def list() -> list[Token_id]:
    return [
      Token_id.PLUS,
      Token_id.MINUS,
      Token_id.STAR,
      Token_id.DIV
    ]

class Simple_expression(Expression):
  # <simple_expression> ::= <term> {("+" | "-" | "or") <term>}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: raise Exception("The expression must have at least one token")

    nodes: list[Syntax_node] = []
    term_tokens: list[Token] = []
    parenthesis_stack: list[Token] = []

    lower_precedence_operators = ["+", "-", "or"]
    operator_ids = [*Arithmetic_operator.list(), *Logic_operator.list(), *Relational_operator.list()]
    unary_operator_precedence = [*operator_ids, Token_id.LEFT_PARENTHESIS]
    is_unary_operator = lambda token, context: (
      token.id == Token_id.MINUS and
      (context == None or context.id in unary_operator_precedence)
    )

    index = 0
    for token in tokens:
      previous_token = tokens[index-1] if index > 0 else None
      next_token = tokens[index+1] if index < len(tokens)-1 else None

      if token.id == Token_id.LEFT_PARENTHESIS:
        parenthesis_stack.append(token)

      if token.id == Token_id.RIGHT_PARENTHESIS:
        try: parenthesis_stack.pop()
        except: raise Exception(f"Closing parenthesis without corresponding opening parenthesis at {position_of(token)}")

      if (
        token.value in lower_precedence_operators and
        not is_unary_operator(token, context=previous_token) and
        len(parenthesis_stack) == 0
      ):
        if previous_token == None:
          raise Exception(f"Missing expression before operator at {position_of(token)}")

        if previous_token.id in unary_operator_precedence:
          raise Exception(f"Token [{token.value}] cannot be used as an unary operator at {position_of(token)}")

        if next_token == None:
          raise Exception(f"Missing expression after operator at {position_of(token)}")
        
        if len(term_tokens) > 0:
          nodes.append(Term_expression().interpret(term_tokens))
          term_tokens = []

        if token.id in Arithmetic_operator.list():
          nodes.append(Arithmetic_operator().interpret([token]))
        else: nodes.append(Logic_operator().interpret([token]))
      
      else: term_tokens.append(token)
      index += 1

    nodes.append(Term_expression().interpret(term_tokens))

    return Syntax_node(
      id = Syntax_node_id.SIMPLE_EXPRESSION,
      children = nodes
    )

class Term_expression(Expression):
  # <term> ::= <factor> {("*" | "div" | "and") <factor>}

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: raise Exception("The expression must have at least one token")

    nodes: list[Syntax_node] = []
    factor_tokens: list[Token] = []
    parenthesis_stack: list[Token] = []

    higher_precedence_operators = ["*", "div", "and"]
    operator_ids = [*Arithmetic_operator.list(), *Logic_operator.list(), *Relational_operator.list()]
    unary_operator_precedence = [*operator_ids, Token_id.LEFT_PARENTHESIS]

    index = 0
    for token in tokens:
      previous_token = tokens[index-1] if index > 0 else None
      next_token = tokens[index+1] if index < len(tokens)-1 else None

      if token.id == Token_id.LEFT_PARENTHESIS:
        parenthesis_stack.append(token)

      if token.id == Token_id.RIGHT_PARENTHESIS:
        try: parenthesis_stack.pop()
        except: raise Exception(f"Closing parenthesis without corresponding opening parenthesis at {position_of(token)}")

      if token.value in higher_precedence_operators and len(parenthesis_stack) == 0:
        if previous_token == None:
          raise Exception(f"Missing expression before operator at {position_of(token)}")

        if previous_token.id in unary_operator_precedence:
          raise Exception(f"Token [{token.value}] cannot be used as an unary operator at {position_of(token)}")

        if next_token == None:
          raise Exception(f"Missing expression after operator at {position_of(token)}")
        
        if len(factor_tokens) > 0:
          nodes.append(Factor_expression().interpret(factor_tokens))
          factor_tokens = []

        if token.id in Arithmetic_operator.list():
          nodes.append(Arithmetic_operator().interpret([token]))
        else: nodes.append(Logic_operator().interpret([token]))
      
      else: factor_tokens.append(token)
      index += 1

    nodes.append(Factor_expression().interpret(factor_tokens))

    if len(nodes) == 1: return nodes[0]
    else: return Syntax_node(
      id = Syntax_node_id.TERM,
      children = nodes
    )

class Factor_expression(Expression):
  # <factor> ::= <identifier> | <invocation> | <int_const> | <boolean_const> | "not" <factor> | "-" <factor> | "(" <complex_expression> ")"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0: raise Exception("The factor must have at least one token")

    first_token = tokens[0]
    second_token = tokens[1] if len(tokens) > 1 else None

    if first_token.id == Token_id.IDENTIFIER:
      if second_token is not None:
        if second_token.id == Token_id.LEFT_PARENTHESIS:
          start_index = 1
          end_index = start_index + end_of_nested_structure(
            tokens[start_index:],
            Token_id.LEFT_PARENTHESIS,
            Token_id.RIGHT_PARENTHESIS
          )

          if len(tokens[end_index+1:]) != 0:
            raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")
          
          return Invocation().interpret(tokens[:end_index+1])
        else: raise Exception(f"Unexpected token [{second_token.value}] at {position_of(second_token)}")
      else: return Identifier_expression().interpret([first_token])

    elif first_token.id == Token_id.INT_CONST:
      if second_token is not None:
        raise Exception(f"Unexpected token [{second_token.value}] at {position_of(second_token)}")
      
      return Integer_constant().interpret([first_token])

    elif first_token.id == Token_id.BOOLEAN_CONST:
      if second_token is not None:
        raise Exception(f"Unexpected token [{second_token.value}] at {position_of(second_token)}")
      
      return Boolean_constant().interpret([first_token])

    elif first_token.id == Token_id.NOT:
      if second_token is None:
        raise Exception(f"Expected a factor after logic operator at {position_of(first_token)}")
      
      return Syntax_node(
        id = Syntax_node_id.FACTOR,
        children = [
          Logic_operator().interpret([first_token]),
          Factor_expression().interpret(tokens[1:])
        ]
      )
    
    elif first_token.id == Token_id.MINUS:
      if second_token is None:
        raise Exception(f"Expected a factor after arithmetic operator at {position_of(first_token)}")
      
      return Syntax_node(
        id = Syntax_node_id.FACTOR,
        children = [
          Arithmetic_operator().interpret([first_token]),
          Factor_expression().interpret(tokens[1:])
        ]
      )

    elif first_token.id == Token_id.LEFT_PARENTHESIS:
      start_index = 0
      end_index = end_of_nested_structure(
        tokens[start_index:],
        Token_id.LEFT_PARENTHESIS,
        Token_id.RIGHT_PARENTHESIS
      )

      if len(tokens[end_index+1:]) != 0:
        raise Exception(f"Unexpected token [{tokens[end_index+1].value}] at {position_of(tokens[end_index+1])}")
      
      return Complex_expression().interpret(tokens[1:end_index])

    else: raise Exception(f"Unexpected token [{first_token.value}] at {position_of(first_token)}")

class Integer_constant(Expression):
  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Missing integer constant")
    
    if len(tokens) > 1:
      raise Exception(f"Unexpected token [{tokens[1].value}] at {position_of(tokens[1])}")

    if tokens[0].id != Token_id.INT_CONST:
      raise Exception(f"Expected integer at {position_of(tokens[0])}")

    return Syntax_node(
      id = Syntax_node_id.INT_CONST,
      value = tokens[0].value
    )

class Boolean_constant(Expression):
  # <boolean_const> ::= "false" | "true"

  def interpret(self, tokens: list[Token]) -> Syntax_node:
    if len(tokens) == 0:
      raise Exception("Missing boolean constant")
    
    if len(tokens) > 1:
      raise Exception(f"Unexpected token [{tokens[1].value}] at {position_of(tokens[1])}")

    if tokens[0].id != Token_id.BOOLEAN_CONST:
      raise Exception(f"Expected boolean at {position_of(tokens[0])}")

    return Syntax_node(
      id = Syntax_node_id.BOOLEAN_CONST,
      value = tokens[0].value
    )

from compiler_types.syntax_node_id import Syntax_node_id

class Syntax_node():
  def __init__(
    self,
    id: Syntax_node_id,
    value: str | list[str] = None,
    children: list["Syntax_node"] = []
  ):
    self.id = id
    self.value = value
    self.children = children

  def to_dict(self):
    return {
      "id": self.id.name,
      "value": self.value,
      "children": [child.to_dict() for child in self.children]
    }

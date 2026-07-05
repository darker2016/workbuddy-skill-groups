"""共享异常。"""


class SkillsCreatorError(Exception):
    """skillscreator 所有内部错误的基类。"""

    def __init__(self, message: str, hint: str = "") -> None:
        super().__init__(message)
        self.hint = hint


class SlugCollisionError(SkillsCreatorError):
    """生成的 slug 与现有目录冲突。"""


class TemplateNotFoundError(SkillsCreatorError):
    """指定的 --category / --template 不存在。"""


class ValidationError(SkillsCreatorError):
    """lint / doctor 发现的违规。"""

    def __init__(self, violations, hint: str = "") -> None:
        self.violations = violations if isinstance(violations, list) else [violations]
        msg = f"共 {len(self.violations)} 项违规:\n" + "\n".join(
            f"  - {v}" for v in self.violations
        )
        super().__init__(msg, hint)

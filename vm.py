"""PASO stack-based bytecode virtual machine."""

import math
from typing import Any, Dict, List, Optional, Tuple

from compiler import BytecodeInstruction


class VMError(Exception):
    """Raised when bytecode execution fails."""


class VirtualMachine:
    def __init__(self, bytecode: List[BytecodeInstruction],
                 functions: Dict[str, Tuple[int, List[str]]],
                 verbose: bool = False, input_fn=None, output_fn=None):
        self.bytecode = bytecode
        self.functions = functions
        self.stack: List[Any] = []
        self.instruction_pointer = 0
        self.global_variables: Dict[str, Any] = {}
        self.local_variables: Optional[Dict[str, Any]] = None
        self.call_stack: List[Tuple[int, Optional[Dict[str, Any]]]] = []
        self.verbose = verbose
        self.input_fn = input_fn or input
        self.output_fn = output_fn or print
        self.native_functions = {
            "abs": (1, abs),
            "len": (1, self.native_len),
            "max": (2, max),
            "min": (2, min),
        }

    def push(self, value: Any):
        self.stack.append(value)
        if self.verbose:
            print(f"  PUSH {value!r} -> {self.stack!r}")

    def pop(self):
        if not self.stack:
            raise VMError("Stack underflow")
        value = self.stack.pop()
        if self.verbose:
            print(f"  POP {value!r} -> {self.stack!r}")
        return value

    def peek(self):
        if not self.stack:
            raise VMError("Stack underflow")
        return self.stack[-1]

    def load_variable(self, name: str):
        if self.local_variables is not None and name in self.local_variables:
            return self.local_variables[name]
        if name in self.global_variables:
            return self.global_variables[name]
        raise VMError(f"Undefined variable: {name}")

    def store_variable(self, name: str, value: Any):
        if self.local_variables is not None:
            self.local_variables[name] = value
        else:
            self.global_variables[name] = value

    def call_function(self, operand):
        name, argument_count = operand
        if name in self.native_functions:
            arity, function = self.native_functions[name]
            if argument_count != arity:
                raise VMError(f"Built-in {name} expects {arity} argument(s), got {argument_count}")
            args = [self.pop() for _ in range(argument_count)]
            try:
                self.push(function(*args))
            except (TypeError, ValueError) as exc:
                raise VMError(f"{name}(): {exc}") from exc
            return True

        if name not in self.functions:
            raise VMError(f"Undefined function: {name}")
        address, parameters = self.functions[name]
        if argument_count != len(parameters):
            raise VMError(
                f"Function {name} expects {len(parameters)} arguments, got {argument_count}"
            )
        args = [self.pop() for _ in range(argument_count)]
        self.call_stack.append((self.instruction_pointer + 1,
                                None if self.local_variables is None else self.local_variables.copy()))
        self.local_variables = dict(zip(parameters, args))
        self.instruction_pointer = address
        return False

    def execute_instruction(self, instruction: BytecodeInstruction) -> bool:
        op, operand = instruction.opcode, instruction.operand
        if self.verbose:
            print(f"IP {self.instruction_pointer:04d}: {instruction} | stack={self.stack!r}")

        if op == BytecodeInstruction.PUSH:
            self.push(operand)
        elif op == BytecodeInstruction.POP:
            self.pop()
        elif op == BytecodeInstruction.DUP:
            self.push(self.peek())
        elif op == BytecodeInstruction.LOAD:
            self.push(self.load_variable(operand))
        elif op == BytecodeInstruction.STORE:
            self.store_variable(operand, self.pop())
        elif op == BytecodeInstruction.TO_INT:
            value = self.pop()
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise VMError("repeat count must be a finite number")
            self.push(int(value))
        elif op == BytecodeInstruction.ADD:
            right, left = self.pop(), self.pop()
            self.push(str(left) + str(right) if isinstance(left, str) or isinstance(right, str)
                      else left + right)
        elif op == BytecodeInstruction.SUB:
            right, left = self.pop(), self.pop()
            self.push(left - right)
        elif op == BytecodeInstruction.MUL:
            right, left = self.pop(), self.pop()
            self.push(left * right)
        elif op == BytecodeInstruction.DIV:
            right, left = self.pop(), self.pop()
            if right == 0:
                raise VMError("Division by zero")
            self.push(left / right)
        elif op == BytecodeInstruction.IDIV:
            right, left = self.pop(), self.pop()
            if right == 0:
                raise VMError("Division by zero")
            self.push(int(left // right))
        elif op == BytecodeInstruction.EQ:
            right, left = self.pop(), self.pop()
            self.push(left == right)
        elif op == BytecodeInstruction.LT:
            right, left = self.pop(), self.pop()
            self.push(left < right)
        elif op == BytecodeInstruction.GT:
            right, left = self.pop(), self.pop()
            self.push(left > right)
        elif op == BytecodeInstruction.AND:
            right, left = self.pop(), self.pop()
            self.push(bool(left) and bool(right))
        elif op == BytecodeInstruction.OR:
            right, left = self.pop(), self.pop()
            self.push(bool(left) or bool(right))
        elif op == BytecodeInstruction.NOT:
            self.push(not self.pop())
        elif op == BytecodeInstruction.JUMP:
            self.instruction_pointer = operand
            return False
        elif op == BytecodeInstruction.JUMP_IF_FALSE:
            if not self.pop():
                self.instruction_pointer = operand
                return False
        elif op == BytecodeInstruction.JUMP_IF_TRUE:
            if self.pop():
                self.instruction_pointer = operand
                return False
        elif op == BytecodeInstruction.CALL:
            return self.call_function(operand)
        elif op == BytecodeInstruction.RETURN:
            value = self.pop()
            if not self.call_stack:
                raise VMError("RETURN executed without an active function call")
            return_ip, previous_locals = self.call_stack.pop()
            self.local_variables = previous_locals
            self.push(value)
            self.instruction_pointer = return_ip
            return False
        elif op == BytecodeInstruction.OUTPUT:
            self.output_fn(self.pop())
        elif op == BytecodeInstruction.INPUT:
            prompt = self.pop()
            raw = self.input_fn(str(prompt))
            try:
                value = float(raw) if "." in raw else int(raw)
            except ValueError:
                value = raw
            self.store_variable(operand, value)
        elif op == BytecodeInstruction.HALT:
            self.instruction_pointer = len(self.bytecode)
            return False
        elif op == BytecodeInstruction.NOP:
            pass
        else:
            raise VMError(f"Unknown opcode: {op}")
        return True

    def run(self):
        while 0 <= self.instruction_pointer < len(self.bytecode):
            previous_ip = self.instruction_pointer
            try:
                increment = self.execute_instruction(self.bytecode[previous_ip])
            except VMError:
                raise
            except (ArithmeticError, TypeError, ValueError, OverflowError) as exc:
                raise VMError(str(exc)) from exc
            if increment and self.instruction_pointer == previous_ip:
                self.instruction_pointer += 1
        if self.stack:
            # Well-formed compiled programs leave no temporary values behind.
            raise VMError(f"Program finished with a non-empty operand stack: {self.stack!r}")
        return self.global_variables

    @staticmethod
    def native_len(value):
        if not isinstance(value, str):
            raise TypeError("expects a string")
        return len(value)


def run_vm(bytecode, functions, verbose: bool = False, input_fn=None, output_fn=None):
    machine = VirtualMachine(bytecode, functions, verbose, input_fn, output_fn)
    return machine.run()

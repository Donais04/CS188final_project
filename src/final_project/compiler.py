from final_project.custom_datatypes import Int_32_Bit
from final_project.customSyntaxError import MipsSyntaxError

def isInt(value):
    """returns True if the value can be converted into an int, and False otherwise"""
    try:
        int(value)
        return True
    except:
        return False

class Compiler:
    def __init__(self):
        self.registers = {
            "$zero": Int_32_Bit(), "$at": Int_32_Bit(), "$v0": Int_32_Bit(), "$v1": Int_32_Bit(), 
            "$a0": Int_32_Bit(), "$a1": Int_32_Bit(), "$a2": Int_32_Bit(), "$a3": Int_32_Bit(),
            "$t0": Int_32_Bit(), "$t1": Int_32_Bit(), "$t2": Int_32_Bit(), "$t3": Int_32_Bit(),
            "$t4": Int_32_Bit(), "$t5": Int_32_Bit(), "$t6": Int_32_Bit(), "$t7": Int_32_Bit(),
            "$s0": Int_32_Bit(), "$s1": Int_32_Bit(), "$s2": Int_32_Bit(), "$s3": Int_32_Bit(),
            "$s4": Int_32_Bit(), "$s5": Int_32_Bit(), "$s6": Int_32_Bit(), "$s7": Int_32_Bit(),
            "$t8": Int_32_Bit(), "$t9": Int_32_Bit(), "$k0": Int_32_Bit(), "$k1": Int_32_Bit(),
            "$gp": Int_32_Bit(), "$sp": Int_32_Bit(), "$fp": Int_32_Bit(), "$ra": Int_32_Bit(),
            "$pc": Int_32_Bit(), "$hi": Int_32_Bit(), "$lo": Int_32_Bit()
        }

    def set_register(self, destination_register: str, value: int):
        self.registers[destination_register].set_value(value)

    def get_registers(self):
        return self.registers

    def print_registers(self) -> None:
        print("### Start ###")
        for i in self.registers:
            print(i, self.get_signed_value(self.registers[i].get_value()))
        print("### End ###")

    def get_signed_value(self, value) -> int:
        """
            converts values into their signed versions. Made by ChatGPT
        """
        if value & 0x80000000:
            return value - 0x100000000
        return value

    def program_split(self, program: str) -> list:
        """Divides the program from a big string into a list of individual words and floats"""
        program_lines = program.split("\r\n")
        program_words = []
        for i in range(len(program_lines)):
            program_words.append(program_lines[i].split(" "))
            for j in range(len(program_words[i])):
                try:
                    program_words[i][j] = int(program_words[i][j])
                except ValueError:
                    pass
        return program_words

    def compile(self, program: str):
        program_list = self.program_split(program)

        # https://www.dsi.unive.it/~gasparetto/materials/MIPS_Instruction_Set.pdf
        instruction_dictionary = {
            "add": self.instr_add, "sub": self.instr_sub, "addi": self.instr_addi, "mul": self.instr_mul, "mult": self.instr_mult, "div": self.instr_div,
            "and": self.instr_and, "or": self.instr_or, "andi": self.instr_andi, "ori": self.instr_ori, "xor": self.instr_xor, "sll": self.instr_sll,
            "srl": self.instr_srl, "li": self.instr_li, "mfhi": self.instr_mfhi, "mflo": self.instr_mflo, "move": self.instr_move, "j": self.instr_j,
            "beq": self.instr_beq, "bne": self.instr_bne
        }

        num_of_instructions_ran = 0

        # for every line of code, perform its action then increment register $pc
        while self.registers["$pc"].get_value() < len(program_list):
            args = program_list[self.registers["$pc"].get_value()].copy()
            args.pop(0)
            try:
                # check to see what instruction we have to perform, then run the instruction
                jump = instruction_dictionary[program_list[self.registers["$pc"].get_value()][0]](args)
            except KeyError:
                raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Unknown instruction '{program_list[self.registers["$pc"].get_value()][0]}'", 400)
            # increments register $pc to move onto the next instruction by "jump" which is always 1 except when from jump or branch statements
            self.set_register("$pc", self.registers["$pc"].get_value() + jump)

            num_of_instructions_ran += 1
            if num_of_instructions_ran > 50000:
                raise MipsSyntaxError("Timeout Error: Over 50,000 instructions ran at once. Be sure there are no infinite loops",400)


    def instr_add(self, args: list) -> int:
        """
            adds registers
            args[0] = destination register
            args[1] = addend register
            args[2] = addend register 2 judgement day
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'add' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'add' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()
        self.set_register(args[0], register_1 + register_2)
        return 1

    def instr_sub(self, args: list) -> int:
        """
            subtracts registers
            args[0] = destination register
            args[1] = minuend register
            args[2] = subtrahend register
            (minuend - subtrahend = difference)
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'sub' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'sub' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()
        self.set_register(args[0], register_1 - register_2)
        return 1


    def instr_addi(self, args: list) -> int:
        """
            add immediate
            args[0] = destination register
            args[1] = addend register
            args[2] = addend immediate
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'addi' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'addi' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'addi' expected an integer but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        self.set_register(args[0], register_1 + args[2])
        return 1

    def instr_mul(self, args: list) -> int:
        """
            multiply without overflow
            args[0] = destination register
            args[1] = factor register
            args[2] = factor register 2 electric boogaloo
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mul' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mul' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()
        self.set_register(args[0], register_1 * register_2)
        return 1

    def instr_mult(self, args: list) -> int:
        """
            multiply
            args[0] = factor register Sr.
            args[1] = factor register Jr.
            upper 32 bits stored in special register hi, lower 32 bits in lo
        """
        if len(args) != 2:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mult' expects 2 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mult' expected a register but received something else", 400)
        
        MASK = 0xFFFFFFFF # ChatGPT taught me how bitmasks work

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        # Convert to signed 32-bit integers
        if register_1 & 0x80000000:
            register_1 -= 0x100000000

        if register_2 & 0x80000000:
            register_2 -= 0x100000000

        product = register_1 * register_2

        self.set_register("$lo", (product & MASK))
        self.set_register("$hi", ((product >> 32) & MASK))
        return 1

    def instr_div(self, args: list) -> int:
        """
            divide
            args[0] = dividend register
            args[1] = divisor register
            quotient stored in special register lo, remainder in hi
        """
        if len(args) != 2:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'div' expects 2 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'div' expected a register but received something else", 400)
        
        MASK = 0xFFFFFFFF # ChatGPT taught me how bitmasks work
        
        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        # Convert to signed 32-bit integers
        register_1 = self.get_signed_value(register_1)
        register_2 = self.get_signed_value(register_2)

        if register_2 == 0:
            raise ZeroDivisionError("Division by zero error")

        quotient = abs(register_1) // abs(register_2)

        if (register_1 < 0) != (register_2 < 0):
            quotient = -quotient

        remainder = register_1 - (quotient * register_2)

        self.set_register("$lo", (quotient & MASK))
        self.set_register("$hi", (remainder & MASK))
        return 1

    def instr_and(self, args: list) -> int:
        """
            bitwise and
            args[0] = destination register
            args[1] = operand register
            args[2] = operand register squared
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'and' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'and' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()

        self.set_register(args[0], register_1 & register_2)
        return 1

    def instr_or(self, args: list) -> int:
        """
            bitwise or
            args[0] = destination register
            args[1] = operand register
            args[2] = operand register 2 (I'm running out of sequel jokes)
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'or' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'or' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()

        self.set_register(args[0], register_1 | register_2)
        return 1

    def instr_andi(self, args: list) -> int:
        """
            bitwise and immediate
            args[0] = destination register
            args[1] = operand register
            args[2] = operand immediate
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'andi' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'andi' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'andi' expected an integer but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()

        self.set_register(args[0], register_1 & args[2])
        return 1

    def instr_ori(self, args: list) -> int:
        """
            bitwise or immediate
            args[0] = destination register
            args[1] = operand register
            args[2] = operand immediate
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ori' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ori' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ori' expected an integer but received something else", 400)
        register_1 = self.registers[args[1]].get_value()

        self.set_register(args[0], register_1 | args[2])
        return 1

    def instr_xor(self, args: list) -> int:
        """
            bitwise xor
            args[0] = destination register
            args[1] = operand register
            args[2] = operand register 2 (I'm running out of sequel jokes)
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'or' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers or args[2] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'or' expected a register but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()
        register_2 = self.registers[args[2]].get_value()

        self.set_register(args[0], register_1 ^ register_2)
        return 1

    def instr_sll(self, args: list) -> int:
        """
            shift left logical
            args[0] = destination register
            args[1] = operand register
            args[2] = constant number of bits to shift by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'sll' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'sll' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'sll' expected an integer but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()

        self.set_register(args[0], register_1 << args[2])
        return 1

    def instr_srl(self, args: list) -> int:
        """
            shift right logical
            args[0] = destination register
            args[1] = operand register
            args[2] = constant number of bits to shift by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'srl' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'srl' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'srl' expected an integer but received something else", 400)
        
        register_1 = self.registers[args[1]].get_value()

        self.set_register(args[0], register_1 >> args[2])
        return 1

    def instr_li(self, args: list) -> int:
        """
            load immediate
            args[0] = destination register
            args[1] = immediate value
        """
        if len(args) != 2:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'li' expects 2 arguments, received {len(args)}", 400)

        if args[0] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'li' expected a register but received something else", 400)

        if not isInt(args[1]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'li' expected an integer but received something else", 400)
        
        self.set_register(args[0], args[1])
        return 1

    def instr_mfhi(self, args: list) -> int:
        """
            move from high
            args[0] = destination register
        """
        if len(args) != 1:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mfhi' expects 1 arguments, received {len(args)}", 400)

        if args[0] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mfhi' expected a register but received something else", 400)

        register_hi = self.registers["$hi"].get_value()
        self.set_register(args[0], register_hi)
        return 1

    def instr_mflo(self, args: list) -> int:
        """
            move from low
            args[0] = destination register
        """
        if len(args) != 1:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mflo' expects 1 arguments, received {len(args)}", 400)

        if args[0] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'mflo' expected a register but received something else", 400)

        register_lo = self.registers["$lo"].get_value()
        self.set_register(args[0], register_lo)
        return 1

    def instr_move(self, args: list) -> int:
        """
            move from register to register
            args[0] = destination register
            args[1] = target register
        """
        if len(args) != 2:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'move' expects 2 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'move' expected a register but received something else", 400)

        self.set_register(args[0], args[1])
        return 1

    def instr_j(self, args: list) -> int:
        """
            jump
            args[0] = amount of lines to jump by
        """
        if len(args) != 1:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'j' expects 1 arguments, received {len(args)}", 400)

        if not isInt(args[0]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'j' expected an integer but received something else", 400)
        
        jump = args[0]
        program_counter = self.registers["$pc"].get_value()

        if program_counter + jump < 0:
            jump = 0
            self.set_register("$pc", -1)

        return jump + 1
    
    def instr_jr(self, args: list) -> int:
        """
            jump by amount in a register
            args[0] = register containing amount of lines to jump by
        """
        if len(args) != 1:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'jr' expects 1 arguments, received {len(args)}", 400)

        if args[0] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'jr' expected a register but received something else", 400)
        
        jump = self.registers[args[0]].get_value()
        program_counter = self.registers["$pc"].get_value()

        if program_counter + jump < 0:
            jump = 0
            self.set_register("$pc", -1)

        return jump + 1

    def instr_beq(self, args: list) -> int:
        """
            branch if equal to
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'beq' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'beq' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'beq' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 == register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

    def instr_bne(self, args: list) -> int:
        """
            branch if not equal to
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bne' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bne' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bne' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 != register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

    def instr_bgt(self, args: list) -> int:
        """
            branch if greater than
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bgt' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bgt' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bgt' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 > register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

    def instr_bge(self, args: list) -> int:
        """
            branch if greater than or equal to
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bge' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bge' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'bge' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 >= register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

    def instr_blt(self, args: list) -> int:
        """
            branch if less than
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'blt' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'blt' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'blt' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 < register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

    def instr_ble(self, args: list) -> int:
        """
            branch if greater than or equal to
            args[0] = operand register 1
            args[1] = operand register 2
            args[2] = amount of lines to jump by
        """
        if len(args) != 3:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ble' expects 3 arguments, received {len(args)}", 400)

        if args[0] not in self.registers or args[1] not in self.registers:
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ble' expected a register but received something else", 400)

        if not isInt(args[2]):
            raise MipsSyntaxError(f"Syntax Error, line {self.registers["$pc"].get_value() + 1}: Instruction 'ble' expected an integer but received something else", 400)

        register_1 = self.registers[args[0]].get_value()
        register_2 = self.registers[args[1]].get_value()

        if register_1 <= register_2:
            jump = args[2]

            program_counter = self.registers["$pc"].get_value()

            if program_counter + jump < 0:
                jump = 0
                self.set_register("$pc", -1)

            return jump + 1

        return 1

        
## Final Project for CS188 - MIPS Assembly Code Editor

### Overview: 
We are making a web based MIPS Assembly code editor and compiler. This app is for people not
familiar with assembly or who don't have a compiler to easily run simple sections of Assembly code.
People will also be able to save their code in the cloud to access it anywhere without having to save it
locally every time. It will also be at least compatible with mobile devices.

### Features: 

- Compile MIPS code
- Output to console
- Editor in browser
- Save files to user
- User registration
- See registers
- Show ads
- Auto logout

## List of supported MIPS instructions with syntax:

Arguments (args) labeled with a $ must take registers. Those without a $ must take integers.

#### add $arg1 $arg2 $arg3
- Adds registers
- arg1 = destination register
- arg2 = addend register 1
- arg3 = addend register 2

#### sub $arg1 $arg2 $arg3
- Subtracts registers
- arg1 = destination register
- arg2 = minuend register 1
- arg3 = subtrahend register 2 (minuend - subtrahend = difference)

#### addi $arg1 $arg2 arg3
- Add immediate
- arg1 = destination register
- arg2 = addend register
- arg3 = addend immediate

#### mul $arg1 $arg2 $arg3
- Multiply without overflow
- arg1 = destination register
- arg2 = factor register 1
- arg3 = factor register 2

#### mult $arg1 $arg2
- Multiply with overflow. Upper 32 bits are stored in hi, lower 32 bits are stored in lo
- arg1 = destination register
- arg2 = addend register 1

#### div $arg1 $arg2
- Divide. Quotient is stored in lo, remainder is stored in hi
- arg1 = dividend register
- arg2 = divisor register

#### and $arg1 $arg2 $arg3
- Bitwise and
- arg1 = destination register
- arg2 = operand register 1
- arg3 = operand register 2

#### or $arg1 $arg2 $arg3
- Bitwise or
- arg1 = destination register
- arg2 = operand register 1
- arg3 = operand register 2

#### andi $arg1 $arg2 arg3
- Bitwise and immediate
- arg1 = destination register
- arg2 = operand register
- arg3 = operand immediate

#### ori $arg1 $arg2 arg3
- Bitwise or immediate
- arg1 = destination register
- arg2 = operand register
- arg3 = operand immediate

#### xor $arg1 $arg2 $arg3
- Bitwise exclusive or
- arg1 = destination register
- arg2 = operand register 1
- arg3 = operand register 2

#### sll $arg1 $arg2 arg3
- Shift left logical
- arg1 = destination register
- arg2 = operand register
- arg3 = number of bits to shift by

#### srl $arg1 $arg2 arg3
- Shift right logical
- arg1 = destination register
- arg2 = operand register
- arg3 = number of bits to shift by

#### li $arg1 arg2
- Load immediate
- arg1 = destination register
- arg2 = immediate value

#### mfhi $arg1
- Move from hi
- arg1 = destination register

#### mflo $arg1
- Move from hi
- arg1 = destination register

#### move $arg1 $arg2
- Move from register to register
- arg1 = destination register
- arg2 = target register

#### j arg1
- Unconditional jump
- arg1 = amount of lines to jump by

#### jr $arg1
- Unconditional jump register
- arg1 = register containing amount of lines to jump by

#### beq $arg1 $arg2 arg3
- Branch if equal to
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### bne $arg1 $arg2 arg3
- Branch if equal to
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### bgt $arg1 $arg2 arg3
- Branch if greater than
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### bge $arg1 $arg2 arg3
- Branch if greater than or equal to
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### blt $arg1 $arg2 arg3
- Branch if less than
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### ble $arg1 $arg2 arg3
- Branch if less than or equal to
- arg1 = operand register 1
- arg2 = operand register 2
- arg3 = amount of lines to jump by

#### Authors: Brandon Valadez (@brandonv1337), Iris Donais (@Donais04), Bernardo Martinez (@CallingBoar), Dalila Hernandez (@dhernandez24)
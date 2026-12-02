// Box.asm - Capstone Part C (K = 04)
// Black box while any key is pressed, white (erased) otherwise.

// K = 04
// Box: 16 pixels wide x 20 rows tall
// Starting screen row = 4

(LOOP)
    // Check keyboard
    @KBD
    D=M
    @BLACK
    D;JGT

    // No key pressed: white
    @WHITE
    0;JMP

(BLACK)
    @color
    M=-1
    @DRAW
    0;JMP

(WHITE)
    @color
    M=0

(DRAW)
    // Starting address = SCREEN + 128
    @SCREEN
    D=A
    @128
    D=D+A
    @ptr
    M=D

    // Draw 20 rows
    @20
    D=A
    @count
    M=D

(ROW)
    @color
    D=M
    @ptr
    A=M
    M=D

    // Move to next screen row
    @32
    D=A
    @ptr
    M=D+M

    // Decrease row counter
    @count
    MD=M-1
    @ROW
    D;JGT

    @LOOP
    0;JMP

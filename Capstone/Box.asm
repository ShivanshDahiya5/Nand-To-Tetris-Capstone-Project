// Box.asm  --  Capstone, K = 45
// While any key is pressed: black box. Key released: box disappears.
//
// Box position (from K = 45):
//   start row    = 45
//   height       = 20 rows
//   width        = 16 * ((45 mod 4) + 1) = 16 * 2 = 32 pixels = 2 words
//   first word   = SCREEN + 32*45 = 16384 + 1440 = 17824
//
// Variables: color (RAM16), addr (RAM17), rows (RAM18)

(LOOP)
    @color
    M=0              // assume no key: white (0)
    @KBD
    D=M
    @DRAW
    D;JEQ            // KBD == 0  -> keep color = 0
    @color
    M=-1             // key pressed -> black (all 16 bits = 1)

(DRAW)
    @17824           // SCREEN + 32*45
    D=A
    @addr
    M=D              // addr = first word of row 45
    @20
    D=A
    @rows
    M=D              // rows = 20

(ROWLOOP)
    @color
    D=M
    @addr
    A=M
    M=D              // left word  (pixels 0-15)
    A=A+1
    M=D              // right word (pixels 16-31)
    @32
    D=A
    @addr
    M=D+M            // addr = addr + 32  (next row)
    @rows
    MD=M-1           // rows = rows - 1
    @ROWLOOP
    D;JGT            // repeat while rows > 0

    @LOOP
    0;JMP

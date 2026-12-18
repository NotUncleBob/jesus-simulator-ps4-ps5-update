/* ABI x86-64 del módulo de Unity para esta versión. */
.text
.intel_syntax noprefix
.globl drawText,measureW,measureH,writeDialog,readRow,moveLeft,moveRight
drawText:
    push rbp
    mov rbp,rsp
    call qword ptr [r13+0x5d8]
    mov rdi,rax
    pop rbp
    jmp translate
.macro measure target
    push rdi
    push rdx
    push rcx
    mov rdi,rsi
    call translate
    mov rsi,rax
    pop rcx
    pop rdx
    pop rdi
    jmp \target
.endm
measureW:
    measure OrigWidth
measureH:
    measure OrigHeight
writeDialog:
    test r15,r15
    je NoDialog
    mov rdi,r15
    call translate
    mov r15,rax
    mov rdi,r14
    call translate
    mov r14,rax
    jmp DialogContinue
readRow:
    mov edx,[rax+0x58]
    mov [rbp-32],edx
    test edx,edx
    je Vibration
    jmp TestLeft
moveLeft:
    cmp dword ptr [rbp-32],2
    je previous
    vmovss xmm0,dword ptr [rax+0x24]
    jmp CameraLeft
moveRight:
    cmp dword ptr [rbp-32],2
    je toggle
    vmovss xmm0,dword ptr [rax+0x24]
    jmp CameraRight
previous:
    mov esi,-1
    jmp applyLanguage
toggle:
    mov esi,1
applyLanguage:
    mov rdi,rbx
    call changeLanguage
    jmp Resume

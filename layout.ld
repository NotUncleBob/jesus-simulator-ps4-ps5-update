NewString = 0x383e370;
NavigationCanvas = 0x1b952a0;
IsLive = 0x4315ee0;
SetCompassUV = 0x46b0f80;
ReadPref = 0x4304ed0;
WritePref = 0x4304810;
SavePrefs = 0x43050e0;
RuntimeType = 0x39d9680;
FindObjects = 0x43177e0;
Dirty = 0x44646a0;
OrigWidth = 0x4452c40;
OrigHeight = 0x4452f50;
DialogContinue = 0x1b68669;
NoDialog = 0x1b687ea;
Vibration = 0x1b7f6fa;
TestLeft = 0x1b7f639;
CameraLeft = 0x1b7f91d;
CameraRight = 0x1b7fa76;
Resume = 0x1b7fbae;
SECTIONS {
    . = 0x1a88700;
    .localization : { *(.text .text.*) *(.rodata .rodata.*) }
    /DISCARD/ : { *(.comment) *(.eh_frame*) *(.note*) }
}

[Setup]
AppName=资金管理
AppVersion=1.0.0
AppPublisher=资金管理
DefaultDirName={autopf}\资金管理
DefaultGroupName=资金管理
OutputBaseFilename=资金管理_安装版
OutputDir=D:\jiankongwenjian\zijin_guanli\installer
Compression=lzma2/ultra64
SolidCompression=yes
SetupIconFile=
UninstallDisplayIcon={app}\资金管理.exe
PrivilegesRequired=lowest

[Languages]
Name: "chinese"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "创建桌面快捷方式"; GroupDescription: "附加图标:"

[Files]
Source: "D:\jiankongwenjian\zijin_guanli\dist\资金管理.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\资金管理"; Filename: "{app}\资金管理.exe"
Name: "{autodesktop}\资金管理"; Filename: "{app}\资金管理.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\资金管理.exe"; Description: "启动资金管理"; Flags: nowait postinstall skipifsilent

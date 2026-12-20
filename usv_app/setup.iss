; Instalador de "SqueakID" (Inno Setup 6: https://jrsoftware.org/isinfo.php)
[Setup]
; AppId = old name "Analizar VUS" (Inno's default AppId before 0.6.0), so SqueakID replaces the old installation
AppId=Analizar VUS
AppName=SqueakID
AppVersion=0.8.0
AppPublisher=Centro de Investigacion en Neurociencias, Universidad de Costa Rica
DefaultDirName={autopf}\SqueakID
DefaultGroupName=SqueakID
UsePreviousGroup=no
OutputDir=instalador
OutputBaseFilename=SqueakID_instalador
Compression=lzma2/ultra64
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequiredOverridesAllowed=dialog
[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"
[InstallDelete]
; shortcuts and program file of versions before 0.6.0 (called "Analizar VUS")
Type: filesandordirs; Name: "{autoprograms}\Analizar VUS"
Type: files; Name: "{autodesktop}\Analizar VUS.lnk"
Type: files; Name: "{app}\AnalizarVUS.exe"
; files of the previous version (libraries and models that this version no longer has)
Type: filesandordirs; Name: "{app}\_internal"
Type: filesandordirs; Name: "{app}\modelos"
[Files]
Source: "dist\SqueakID\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{group}\SqueakID"; Filename: "{app}\SqueakID.exe"
Name: "{autodesktop}\SqueakID"; Filename: "{app}\SqueakID.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\SqueakID.exe"; Description: "{cm:LaunchProgram,SqueakID}"; Flags: nowait postinstall skipifsilent

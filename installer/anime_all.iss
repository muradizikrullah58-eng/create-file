; Inno Setup script for anime_all Windows Setup Installer (GUI + CLI)
; Builds: release_out\anime_all-Setup-win64.exe
; Default shortcut launches anime_all-GUI.exe (windowed graphical UI, no terminal!).
; Preserves %USERPROFILE%\anime_all_settings\ (telegram_config.json, autopilot.json).

#ifndef MyAppVersion
  #define MyAppVersion "1.1.0"
#endif

#define MyAppName "anime_all"
#define MyAppPublisher "anime_all"
#define MyAppGuiExe "anime_all-GUI.exe"
#define MyAppCliExe "anime_all.exe"

[Setup]
AppId={{8F6C8D3E-4A92-4B7A-9C15-A1B2C3D4E5F6}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
OutputDir=..\release_out
OutputBaseFilename=anime_all-Setup-win64
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#MyAppGuiExe}
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create Desktop shortcut for anime_all (Graphical UI)"; GroupDescription: "Additional shortcuts:"

[Files]
Source: "..\release_bin\anime_all-GUI.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\release_bin\anime_all.exe"; DestDir: "{app}"; DestName: "anime_all-CLI.exe"; Flags: ignoreversion
Source: "..\release_bin\rename_episodes.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build_stage\run_autopilot_preview.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build_stage\run_autopilot_go.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\RELEASE_NOTES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\anime_all (Graphical UI)"; Filename: "{app}\{#MyAppGuiExe}"; WorkingDir: "{app}"
Name: "{group}\anime_all (CLI Menu)"; Filename: "{app}\anime_all-CLI.exe"; WorkingDir: "{app}"
Name: "{group}\Rename Episodes"; Filename: "{app}\rename_episodes.exe"; WorkingDir: "{app}"
Name: "{group}\README"; Filename: "{app}\README.md"
Name: "{autodesktop}\anime_all"; Filename: "{app}\{#MyAppGuiExe}"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppGuiExe}"; Description: "Launch anime_all (Graphical UI)"; Flags: postinstall nowait skipifsilent

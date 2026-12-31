; Inno Setup script for anime_all Windows Setup Installer
; Builds: release_out\anime_all-Setup-win64.exe
; Preserves %USERPROFILE%\anime_all_settings\ (telegram_config.json, autopilot.json) on upgrade & uninstall.

#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif

#define MyAppName "anime_all"
#define MyAppPublisher "anime_all"
#define MyAppExeName "anime_all.exe"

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
UninstallDisplayIcon={app}\{#MyAppExeName}
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create Desktop shortcuts for Autopilot Preview and Real Run"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\release_bin\anime_all.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\release_bin\rename_episodes.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build_stage\run_autopilot_preview.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\build_stage\run_autopilot_go.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\RELEASE_NOTES.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\anime_all (Menu)"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{group}\Autopilot Preview (Safe)"; Filename: "{app}\run_autopilot_preview.bat"; WorkingDir: "{app}"
Name: "{group}\Autopilot Real Run (--go)"; Filename: "{app}\run_autopilot_go.bat"; WorkingDir: "{app}"
Name: "{group}\Rename Episodes"; Filename: "{app}\rename_episodes.exe"; WorkingDir: "{app}"
Name: "{group}\README"; Filename: "{app}\README.md"
Name: "{autodesktop}\anime_all Autopilot Preview"; Filename: "{app}\run_autopilot_preview.bat"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{autodesktop}\anime_all Autopilot (--go)"; Filename: "{app}\run_autopilot_go.bat"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\README.md"; Description: "Open README guide"; Flags: postinstall shellexec skipifsilent unchecked

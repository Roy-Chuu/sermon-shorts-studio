[Setup]
AppId={{7F6A3B94-4C81-4D2B-A96E-2E4A72004000}}
AppName=설교 숏츠 스튜디오 v4
AppVersion=4.3.0
AppPublisher=Sermon Shorts Studio
DefaultDirName={localappdata}\Programs\SermonShortsStudio
DefaultGroupName=설교 숏츠 스튜디오
OutputDir=..\release
OutputBaseFilename=SermonShortsStudio_v4.3.0_Windows_Setup
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
CloseApplications=yes
SetupIconFile=..\assets\app_icon.ico
UninstallDisplayIcon={app}\SermonShortsStudio.exe

[Languages]
#if FileExists(CompilerPath + "Languages\Korean.isl")
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
#else
Name: "english"; MessagesFile: "compiler:Default.isl"
#endif

[Files]
Source: "..\dist\SermonShortsStudio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\설교 숏츠 스튜디오 v4"; Filename: "{app}\SermonShortsStudio.exe"
Name: "{userdesktop}\설교 숏츠 스튜디오 v4"; Filename: "{app}\SermonShortsStudio.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "바탕화면에 바로가기 만들기"; GroupDescription: "추가 아이콘:"

[Run]
Filename: "{app}\SermonShortsStudio.exe"; Description: "설교 숏츠 스튜디오 v4 실행"; Flags: nowait postinstall skipifsilent

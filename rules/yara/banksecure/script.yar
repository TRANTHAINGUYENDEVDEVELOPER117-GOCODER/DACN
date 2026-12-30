rule BS_PowerShell_Hidden_Encoded
{
    meta:
        description = "PowerShell chạy ẩn với lệnh bị mã hóa"
        severity = "high"
        group = "encoded_powershell"
        attack = "T1059.001"
        version = "1"
        author = "BankSecure"
    strings:
        $ps = "powershell" ascii wide nocase
        $hidden = /-w(in(dowstyle)?)?\s+(hidden|1)\b/ ascii wide nocase
        $encoded = /-e(nc(odedcommand)?|c)?\s+[A-Za-z0-9+\/=]{40}/ ascii wide nocase
    condition:
        all of them
}

rule BS_PowerShell_Download_Execute
{
    meta:
        description = "PowerShell tải mã từ mạng rồi chạy ngay trong bộ nhớ"
        severity = "high"
        group = "download_and_run"
        attack = "T1105"
        version = "1"
        author = "BankSecure"
    strings:
        $get1 = ".DownloadString(" ascii wide nocase
        $get2 = ".DownloadData(" ascii wide nocase
        $get3 = "Invoke-WebRequest" ascii wide nocase
        $get4 = "Net.WebClient" ascii wide nocase
        $run1 = "Invoke-Expression" ascii wide nocase
        $run2 = /\bIEX\s*[\(\$]/ ascii wide nocase
        $run3 = /\|\s*IEX\b/ ascii wide nocase
        $run4 = "Reflection.Assembly]::Load(" ascii wide nocase
    condition:
        uint16(0) != 0x5A4D and any of ($get*) and any of ($run*)
}

rule BS_WScript_Dropper
{
    meta:
        description = "Script Windows tải file, ghi ra đĩa rồi chạy"
        severity = "high"
        group = "download_and_run"
        attack = "T1059.005"
        version = "1"
        author = "BankSecure"
    strings:
        $shell = "WScript.Shell" ascii wide nocase
        $http1 = "MSXML2.XMLHTTP" ascii wide nocase
        $http2 = "WinHttp.WinHttpRequest" ascii wide nocase
        $http3 = "MSXML2.ServerXMLHTTP" ascii wide nocase
        $write1 = "ADODB.Stream" ascii wide nocase
        $write2 = "SaveToFile" ascii wide nocase
    condition:
        uint16(0) != 0x5A4D and $shell and any of ($http*) and any of ($write*)
}

rule BS_LOLBin_Download
{
    meta:
        description = "Dùng công cụ có sẵn của Windows để tải hoặc chạy mã từ mạng"
        severity = "high"
        group = "download_and_run"
        attack = "T1218"
        limitation = "Tài liệu quản trị và tài liệu bảo mật cũng nhắc tới các lệnh này."
        version = "1"
        author = "BankSecure"
    strings:
        $a = /certutil(\.exe)?\s[^\r\n]{0,60}-urlcache\s[^\r\n]{0,60}https?:/ ascii wide nocase
        $b = /bitsadmin(\.exe)?\s[^\r\n]{0,80}\/transfer\s[^\r\n]{0,80}https?:/ ascii wide nocase
        $c = /mshta(\.exe)?\s+["']?(https?:|javascript:|vbscript:)/ ascii wide nocase
        $d = /regsvr32(\.exe)?\s[^\r\n]{0,60}\/i:https?:/ ascii wide nocase
    condition:
        any of them
}

rule BS_PHP_Web_Shell
{
    meta:
        description = "PHP chạy thẳng lệnh nhận từ trình duyệt (web shell)"
        severity = "critical"
        group = "web_shell"
        attack = "T1505.003"
        version = "1"
        author = "BankSecure"
    strings:
        $php = "<?" ascii
        $run = /\b(eval|assert|system|shell_exec|passthru|popen|proc_open|exec)\s*\(\s*(@\s*)?(base64_decode\s*\(\s*)?\$_(GET|POST|REQUEST|COOKIE)\b/ ascii nocase
    condition:
        $php and $run
}

rule BS_HTML_Smuggling
{
    meta:
        description = "Trang web tự ghép một file ẩn rồi ép tải xuống"
        severity = "medium"
        group = "html_smuggling"
        attack = "T1027.006"
        limitation = "Trang web cho xuất file cũng có thể dùng cách này."
        version = "1"
        author = "BankSecure"
    strings:
        $blob = "new Blob(" ascii nocase
        $decode = "atob(" ascii nocase
        $save1 = "msSaveOrOpenBlob" ascii nocase
        $save2 = "createObjectURL" ascii nocase
        $click = ".click()" ascii nocase
        $payload = /["'][A-Za-z0-9+\/]{1000}/ ascii
    condition:
        $blob and $decode and any of ($save*) and $click and $payload
}

rule BS_Base64_Executable
{
    meta:
        description = "File chạy của Windows được giấu dưới dạng Base64"
        severity = "high"
        group = "hidden_executable"
        attack = "T1027"
        version = "1"
        author = "BankSecure"
    strings:
        $mz = /TV(qQAAMAAAAEAAAA|pQAAIAAAAEAA8A|oAAAAAAAAAAAAA)/ ascii wide
    condition:
        uint16(0) != 0x5A4D and $mz
}

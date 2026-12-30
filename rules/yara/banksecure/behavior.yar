rule BS_Recovery_Sabotage
{
    meta:
        description = "Phá khả năng khôi phục của Windows, hành vi thường gặp ở ransomware"
        severity = "critical"
        group = "delete_backups"
        attack = "T1490"
        version = "1"
        author = "BankSecure"
    strings:
        $a = /vssadmin(\.exe)?["']?\s+delete\s+shadows/ ascii wide nocase
        $b = /wmic(\.exe)?["']?\s+shadowcopy\s+delete/ ascii wide nocase
        $c = /wbadmin(\.exe)?["']?\s+delete\s+(catalog|systemstatebackup)/ ascii wide nocase
        $d = /bcdedit(\.exe)?["']?\s+\/set\s[^\r\n]{0,40}recoveryenabled\s+no/ ascii wide nocase
    condition:
        any of them
}

rule BS_Ransom_Note
{
    meta:
        description = "Nội dung giống thư đòi tiền chuộc"
        severity = "high"
        group = "ransom_note"
        attack = "T1486"
        limitation = "Bài viết trích lại thư đòi tiền chuộc cũng khớp."
        version = "1"
        author = "BankSecure"
    strings:
        $lock1 = "files have been encrypted" ascii wide nocase
        $lock2 = "files are encrypted" ascii wide nocase
        $lock3 = "files were encrypted" ascii wide nocase
        $pay1 = "bitcoin" ascii wide nocase
        $pay2 = "monero" ascii wide nocase
        $pay3 = ".onion" ascii wide nocase
        $key1 = "decryption key" ascii wide nocase
        $key2 = "private key" ascii wide nocase
        $key3 = "decryptor" ascii wide nocase
    condition:
        any of ($lock*) and any of ($pay*) and any of ($key*)
}

rule BS_Process_Injection
{
    meta:
        description = "Nhắc tới đủ bộ hàm chèn mã vào tiến trình khác"
        severity = "high"
        group = "remote_injection"
        attack = "T1055"
        limitation = "Trình gỡ lỗi và phần mềm bảo mật cũng dùng các hàm này."
        version = "1"
        author = "BankSecure"
    strings:
        $alloc1 = "VirtualAllocEx" ascii wide fullword
        $alloc2 = "NtUnmapViewOfSection" ascii wide fullword
        $write1 = "WriteProcessMemory" ascii wide fullword
        $write2 = "NtWriteVirtualMemory" ascii wide fullword
        $start1 = "CreateRemoteThread" ascii wide fullword
        $start2 = "NtCreateThreadEx" ascii wide fullword
        $start3 = "SetThreadContext" ascii wide fullword
        $start4 = "RtlCreateUserThread" ascii wide fullword
    condition:
        any of ($alloc*) and any of ($write*) and any of ($start*)
}

rule BS_Analysis_Tool_Checks
{
    meta:
        description = "Tìm nhiều công cụ phân tích hoặc máy ảo để lẩn tránh"
        severity = "medium"
        group = "sandbox_evasion"
        attack = "T1497.001"
        version = "1"
        author = "BankSecure"
    strings:
        $a = "ollydbg" ascii wide nocase
        $b = "x64dbg" ascii wide nocase
        $c = "wireshark" ascii wide nocase
        $d = "procmon" ascii wide nocase
        $e = "SbieDll" ascii wide nocase
        $f = "VBoxService" ascii wide nocase
        $g = "vmtoolsd" ascii wide nocase
        $h = "immunitydebugger" ascii wide nocase
    condition:
        4 of them
}

rule BS_Cryptominer
{
    meta:
        description = "Có địa chỉ máy chủ đào tiền mã hóa"
        severity = "high"
        group = "cryptominer"
        attack = "T1496"
        limitation = "Phần mềm đào tiền do người dùng tự cài cũng khớp."
        version = "1"
        author = "BankSecure"
    strings:
        $pool = /stratum2?\+(tcp|ssl|tls):\/\// ascii wide nocase
    condition:
        $pool
}

rule BS_Browser_Password_Theft
{
    meta:
        description = "Đọc và giải mã kho mật khẩu của trình duyệt"
        severity = "high"
        group = "browser_credentials"
        attack = "T1555.003"
        version = "1"
        author = "BankSecure"
    strings:
        $store = "Login Data" ascii wide fullword
        $query = "password_value" ascii wide
        $decrypt = "CryptUnprotectData" ascii wide
    condition:
        all of them
}

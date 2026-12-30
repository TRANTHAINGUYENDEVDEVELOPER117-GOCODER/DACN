rule BS_PDF_Auto_Action
{
    meta:
        description = "PDF tự chạy mã hoặc mở chương trình khi được mở"
        severity = "medium"
        group = "document_auto_run"
        attack = "T1204.002"
        limitation = "Một số biểu mẫu PDF hợp lệ có JavaScript."
        version = "1"
        author = "BankSecure"
    strings:
        $open = /\/(OpenAction|AA)\b/ ascii
        $js = /\/(JavaScript|JS)\b/ ascii
        $launch = /\/Launch\b/ ascii
    condition:
        uint32(0) == 0x46445025 and ($launch or ($open and $js))
}

rule BS_Office_Macro
{
    meta:
        description = "Tài liệu Office đời cũ có macro"
        severity = "low"
        group = "document_macro"
        attack = "T1137"
        limitation = "Macro bị nén nên luật chỉ biết có macro, không đọc được nội dung."
        version = "1"
        author = "BankSecure"
    strings:
        $vba = "_VBA_PROJECT" wide
    condition:
        uint32be(0) == 0xD0CF11E0 and $vba
}

rule BS_Office_Macro_OpenXML
{
    meta:
        description = "Tài liệu Office có macro"
        severity = "low"
        group = "document_macro"
        attack = "T1137"
        limitation = "Macro bị nén nên luật chỉ biết có macro, không đọc được nội dung."
        version = "1"
        author = "BankSecure"
    strings:
        $vba = "vbaProject.bin" ascii
        $types = "[Content_Types].xml" ascii
    condition:
        uint32be(0) == 0x504B0304 and $vba and $types
}

rule BS_UPX_Packed
{
    meta:
        description = "File chạy được nén bằng UPX"
        severity = "low"
        group = "packed"
        attack = "T1027.002"
        limitation = "UPX là công cụ hợp lệ, nhiều phần mềm sạch cũng dùng."
        version = "1"
        author = "BankSecure"
    strings:
        $upx0 = "UPX0" ascii
        $upx1 = "UPX1" ascii
        $magic = "UPX!" ascii
    condition:
        uint16(0) == 0x5A4D and $upx0 in (0..2048) and $upx1 in (0..2048) and $magic
}

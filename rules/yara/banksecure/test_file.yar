rule BS_EICAR_Test_File
{
    meta:
        description = "Tệp thử nghiệm EICAR, không phải mã độc thật"
        severity = "critical"
        group = "known_malware"
        version = "1"
        author = "BankSecure"
    strings:
        // Viết dạng hex để chính file luật không bị phần mềm diệt virus nhận nhầm
        $eicar = { 58 35 4F 21 50 25 40 41 50 5B 34 5C 50 5A 58 35 34 28 50 5E 29 37 43 43 29 37 7D 24 }
    condition:
        filesize <= 128 and $eicar at 0
}

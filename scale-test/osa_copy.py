"""Copy OSAScripts.asi 1.0.8.2 with a DllMain that only returns 1, for osa_reading.exe.   python osa_copy.py <OSAScripts.asi> <copy>"""
import sys

import pefile

DLL_MAIN = 0xE5730
RETURN_1 = bytes.fromhex('b801000000c20c00')  # mov eax, 1; ret 12
pe = pefile.PE(sys.argv[1])
data = bytearray(open(sys.argv[1], 'rb').read())
at = pe.get_offset_from_rva(DLL_MAIN)
data[at:at + len(RETURN_1)] = RETURN_1
open(sys.argv[2], 'wb').write(data)

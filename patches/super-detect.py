#!/usr/bin/env python3
"""Make PBRP ignore the super partition when "system" holds a plain filesystem.

Usage: super-detect.py <path to bootable/recovery>
"""
import sys

path = sys.argv[1] + "/partitionmanager.cpp"
src = open(path).read()

old = """bool TWPartitionManager::Get_Super_Status() {
	return access(Get_Super_Partition().c_str(), F_OK) == 0;
}
"""

new = """bool TWPartitionManager::Get_Super_Status() {
	int fd = open(Get_Super_Partition().c_str(), O_RDONLY | O_CLOEXEC);
	if (fd < 0)
		return false;
	unsigned char ext[2] = {0}, sb[4] = {0};
	bool ext_ok = pread(fd, ext, sizeof(ext), 1080) == sizeof(ext);
	bool sb_ok = pread(fd, sb, sizeof(sb), 1024) == sizeof(sb);
	close(fd);
	if (ext_ok && ext[0] == 0x53 && ext[1] == 0xEF)
		return false; // ext4
	if (sb_ok && sb[0] == 0xE2 && sb[1] == 0xE1 && sb[2] == 0xF5 && sb[3] == 0xE0)
		return false; // erofs
	if (sb_ok && sb[0] == 0x10 && sb[1] == 0x20 && sb[2] == 0xF5 && sb[3] == 0xF2)
		return false; // f2fs
	return true;
}
"""

if src.count(old) != 1:
    sys.exit("super-detect.py: PBRP source changed, patch not applied")
open(path, "w").write(src.replace(old, new))
print("super-detect.py: patched", path)

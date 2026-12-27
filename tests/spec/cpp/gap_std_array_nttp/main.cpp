// Gap reproducer: abseil-cpp NewStrErrorTable with std::array<std::string, kSysNerr> *
#include <array>
#include <string>

static constexpr int kSysNerr = 135;

std::array<std::string, kSysNerr> *NewStrErrorTable();

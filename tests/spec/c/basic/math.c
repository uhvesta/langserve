#include "math.h"

int point_sum(const Point *p) {
    int total = p->x + p->y;
    return DOUBLE(total);
}

uLong scale_val(uInt v, int factor) {
    uLong out = (uLong)v * (uLong)factor;
    if (out > Z_MAX) {
        return Z_MAX;
    }
    return out;
}

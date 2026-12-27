// Gap reproducer: zlib ct_data_s anonymous union fields (fc, dl)
typedef struct ct_data_s {
    union {
        unsigned short freq;
        unsigned short code;
    } fc;
    union {
        unsigned short dad;
        unsigned short len;
    } dl;
} ct_data;

unsigned short get_freq(const ct_data *d) { return d->fc.freq; }
unsigned short get_len(const ct_data *d) { return d->dl.len; }

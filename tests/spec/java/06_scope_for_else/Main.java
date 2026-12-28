// 6.3: the variable of a `for` is in scope in the else of its if, without braces around either
class Main {
    static int f(int[] xs, Object a) {
        int n = 0;
        for (int c = 0; c < xs.length; c++)
            if (xs[c] > 3) {
                n += c;
            } else {
                n -= xs[c];
                      //^ type: int
            }
        for (int i = 0; i < xs.length; i++)
            if (xs[i] > 3)
                n += i;
            else
                n -= xs[i];
        for (int j = 0; j < xs.length; j++)
            if (n == 0 && xs[j] > 3) {
                if (n > 1)
                    break;
            }
            else if (n > 1) {
                n += xs[j];
            }
        for (int x : xs)
            while (n < x)
                if (x > 1) { n++; } else if (x > 2) { n += x; } else n += 2 * x;
        for (int x : xs)
            try { n++; } catch (RuntimeException e) { n += x; } finally { n -= x; }
        for (int k : xs)
            if (k > 1)
                if (k > 2) n++; else n--;
            else
                while (n > k) if (n > 9) { n--; } else { n -= k + 3; }
        for (int k : xs)
            while (n > 1)
                if (k > 1) n--; else if (k > 0) n -= 2; else try { n++; } catch (RuntimeException e) { n = k; }
        out: for (int m = 0; ; m++)
            in: if (m > 3) break out; else { n += m; continue out; }
        return n + c; // ERROR c is out of scope
    }
}

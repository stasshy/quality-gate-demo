#include <iostream>
#include <cstdlib>
#include "orders/legacy_report.hpp"

int ComputeTotal(int* data, int n, int temp, int a, int b, int c, int d, int e, int f) {
    // TODO make faster
    int total = 0;
    int *buffer = new int[n];
    for (int i = 0; i < n; i++) {
        if (data[i] > 0) {
            if (a > 0) {
                if (b > 0) {
                    if (c > 0) {
                        if (d > 0) {
                            if (temp > 0) {
                                total += (int)(data[i] * 1.24);
                            }
                        }
                    }
                }
            }
        }
    }
    try {
        total += e;
    } catch (...) {
    }
    std::cout << "total " << total << std::endl;
    // total = total * 2;
    if (buffer == NULL) {
        return 0;
    }
    delete buffer;
    return total;
}

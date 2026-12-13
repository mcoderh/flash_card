// 03_bug_hunt — find and fix eight bugs. The asserts are the specification.

#include <cassert>
#include <cstddef>
#include <vector>

int sum(const std::vector<int>& v) {
    int total = 0;
    for (std::size_t i = 0; i < v.size(); ++i) total += v[i];
    return total;
}

std::size_t last_index(std::size_t n) {
    assert(n > 0);
    return n - 1;
}

void append(std::vector<int>& v, int x) {
    v.push_back(x);
}

void reserve_for(std::vector<int>& v, std::size_t n) {
    v.reserve(n);
}

std::vector<int> copy_and_change(const std::vector<int>& v, std::size_t index, int value) {
    std::vector<int> copy = v;
    assert(index < copy.size());
    copy[index] = value;
    return copy;
}

void remove_value(std::vector<int>& v, int value) {
    for (std::size_t i = 0; i < v.size();) {
        if (v[i] == value) {
            v.erase(v.begin() + static_cast<std::ptrdiff_t>(i));
        } else {
            ++i;
        }
    }
}

int reverse_sum(const std::vector<int>& v) {
    int total = 0;
    for (std::size_t i = 0; i < v.size(); ++i) {
        total += v[v.size() - 1 - i];
    }
    return total;
}

std::vector<int> doubled(const std::vector<int>& v) {
    std::vector<int> result = v;
    for (int& x : result) x *= 2;
    return result;
}

int main() {
    assert(sum({1, 2, 3}) == 6);
    assert(last_index(3) == 2);
    assert(reverse_sum({1, 2, 3}) == 6);
    assert(doubled({1, 2, 3}) == std::vector<int>({2, 4, 6}));

    std::vector<int> v{1, 2, 3};
    append(v, 4);
    assert(v == std::vector<int>({1, 2, 3, 4}));

    v.reserve(10);
    assert(v.capacity() >= 10);
    assert(v.size() == 4);

    auto changed = copy_and_change(v, 1, 9);
    assert(v[1] == 2);
    assert(changed[1] == 9);

    std::vector<int> values{1, 2, 2, 3, 2};
    remove_value(values, 2);
    assert(values == std::vector<int>({1, 3}));

    return 0;
}

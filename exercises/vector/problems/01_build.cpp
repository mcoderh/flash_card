// 01_build — vector fundamentals (exercise)
//
// Fill in every TODO. The asserts in main() are the specification.

#include <cassert>
#include <cstddef>
#include <numeric>
#include <type_traits>
#include <utility>
#include <vector>

std::vector<int> make_initial() {
    // TODO: return {2, 4, 6}
    return {};
}

std::vector<int> make_count(std::size_t n) {
    // TODO: construct n value-initialized ints
    (void)n;
    return {};
}

std::vector<int> make_filled(std::size_t n, int value) {
    // TODO: construct n copies of value
    (void)n;
    (void)value;
    return {};
}

void append(std::vector<int>& v, int x) {
    // TODO: append x
    (void)v;
    (void)x;
}

int sum(const std::vector<int>& v) {
    // TODO: sum with a range-for
    (void)v;
    return 0;
}

void replace_middle(std::vector<int>& v, int value) {
    // TODO: replace the middle element, guarding empty
    (void)v;
    (void)value;
}

void reserve_for(std::vector<int>& v, std::size_t n) {
    // TODO: reserve capacity for n
    (void)v;
    (void)n;
}

void resize_to(std::vector<int>& v, std::size_t n) {
    // TODO: change size to n
    (void)v;
    (void)n;
}

void clear_keep_capacity(std::vector<int>& v) {
    // TODO: clear without releasing capacity
    (void)v;
}

std::vector<int> copy_and_change(const std::vector<int>& v, std::size_t index, int value) {
    // TODO: return a changed copy, leaving v unchanged
    (void)v;
    (void)index;
    (void)value;
    return {};
}

std::vector<int> move_out(std::vector<int>& v) {
    // TODO: move v out
    (void)v;
    return {};
}

int reverse_sum(const std::vector<int>& v) {
    // TODO: sum in reverse using reverse iterators
    (void)v;
    return 0;
}

int main() {
    auto a = make_initial();
    assert(a == std::vector<int>({2, 4, 6}));

    auto b = make_count(4);
    assert(b.size() == 4);
    for (int x : b) assert(x == 0);

    auto c = make_filled(3, 7);
    assert(c.size() == 3);
    for (int x : c) assert(x == 7);

    std::vector<int> v{1, 2, 3};
    append(v, 4);
    assert(v.size() == 4);
    assert(v.back() == 4);
    assert(sum(v) == 10);

    replace_middle(v, 9);
    assert(v[1] == 9);

    v.reserve(20);
    assert(v.capacity() >= 20);
    assert(v.size() == 4);

    resize_to(v, 6);
    assert(v.size() == 6);
    assert(v[4] == 0 && v[5] == 0);

    v.clear();
    assert(v.empty());
    assert(v.capacity() >= 20);

    auto original = std::vector<int>{1, 2, 3};
    auto changed = copy_and_change(original, 1, 99);
    assert(original[1] == 2);
    assert(changed[1] == 99);

    auto source = std::vector<int>{1, 2, 3};
    auto moved = move_out(source);
    assert(moved == std::vector<int>({1, 2, 3}));
    source.clear();
    source.push_back(5);
    assert(source.front() == 5);

    assert(reverse_sum(moved) == 6);
    assert(moved.front() == 1);
    assert(moved.back() == 3);
    assert(moved.data() == &moved[0]);
    assert(moved.at(1) == 2);

    assert(*moved.begin() == 1);
    assert(*(moved.end() - 1) == 3);
    assert(*moved.cbegin() == 1);
    assert(*(moved.cend() - 1) == 3);
    assert(*moved.rbegin() == 3);
    assert(*(moved.rend() - 1) == 1);
    assert(*moved.crbegin() == 3);
    assert(*(moved.crend() - 1) == 1);

    static_assert(std::is_same_v<std::vector<int>::value_type, int>);
    static_assert(std::is_same_v<decltype(moved.size()), std::vector<int>::size_type>);

    return 0;
}

// 04_probe — implementation probe (exercise). Assert portable guarantees; print observations.
// Fill in every TODO.

#include <cassert>
#include <cstddef>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <type_traits>
#include <utility>
#include <vector>

std::vector<std::size_t> growth_sequence() {
    // TODO: append 20 ints and record capacity whenever it changes.
    return {};
}

bool contiguous() {
    // TODO: verify data()+i == &v[i] for every element.
    return false;
}

bool reserve_keeps_pointer() {
    // TODO: reserve 100, push 50, and report whether data() stayed put.
    return false;
}

bool move_steals_buffer() {
    // TODO: move a vector and report whether the destination reused the buffer.
    // Reuse the moved-from source safely before returning.
    return false;
}

bool vector_bool_proxy() {
    // TODO: prove operator[] returns a proxy, and that a bool copy is independent.
    return false;
}


bool size_minus_one_wraps() {
    // TODO: show that size() - 1 wraps on an empty vector.
    return false;
}

bool at_throws() {
    // TODO: prove that .at(3) on a 3-element vector throws out_of_range.
    return false;
}

struct ThrowingMove {
    static int copies;
    static int moves;
    ThrowingMove() = default;
    ThrowingMove(const ThrowingMove&) { ++copies; }
    ThrowingMove(ThrowingMove&&) noexcept(false) { ++moves; }
};
int ThrowingMove::copies = 0;
int ThrowingMove::moves = 0;

bool reallocation_uses_copy() {
    // TODO: reset the counters and show that a throwing move causes a copy
    // during reallocation.
    return false;
}

int main() {
    const auto caps = growth_sequence();
    assert(!caps.empty());
    assert(caps.back() >= 20);
    std::cout << "capacities:";
    for (auto c : caps) std::cout << ' ' << c;
    std::cout << '\n';

    assert(contiguous());
    const bool stable = reserve_keeps_pointer();
    const bool stole = move_steals_buffer();
    assert(vector_bool_proxy());
    assert(size_minus_one_wraps());
    assert(at_throws());
    assert(reallocation_uses_copy());

    std::cout << "sizeof(vector<int>)=" << sizeof(std::vector<int>) << '\n';
    std::cout << "reserve_keeps_pointer=" << (stable ? "yes" : "no") << '\n';
    std::cout << "move_steals_buffer=" << (stole ? "yes" : "no") << '\n';

    return 0;
}

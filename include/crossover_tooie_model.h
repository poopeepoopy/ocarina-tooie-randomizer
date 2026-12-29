// Reads the models of Tooie's that are shown as items (crossover_items.h): Ocarina
// draws them for its own, and Tooie where another item's place was. Throws
// std::runtime_error.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <map>
#include <stdexcept>
#include <utility>
#include <vector>

#include "crossover_items.h"

// The commands are the N64's own. In a vertex command (0x01) the second word is the
// first one's place in vertices, in 0xFD the texture's place in the model as it was read.
struct CrossoverTooieModel {
    struct Vertex {
        int16_t at[3];
        int16_t st[2];
        uint8_t color[4];
    };
    std::vector<Vertex> vertices;
    std::vector<std::pair<uint32_t, uint32_t>> commands;
    size_t textures_end = 0;
    std::array<float, 3> middle{};
    float extent = 0; // its longest side
};

// Reads a model of Tooie's in the pose it is stored in, only with the limbs down.
class CrossoverTooieReader {
  public:
    CrossoverTooieReader(CrossoverTooieModel& model, const std::vector<uint8_t>& data, const CrossoverTooieLook& look)
        : mModel(model), mData(data), mLook(look) {
    }

    void Read() {
        Check(Be32(0) == 0xB, "not a model");
        mLists = Be32(0xC) + 8;
        mTextures = 0x50 + 8 + 8 * Be16(0x54);
        mModel.textures_end = std::min<size_t>(0x50 + Be32(0x50), mData.size());
        const size_t vertices = Be32(0x10) + 0x18, count = Be16(0x46);
        for (size_t i = 0; i < count; ++i) {
            const size_t at = vertices + 16 * i;
            CrossoverTooieModel::Vertex vertex{};
            for (int k = 0; k < 3; ++k) {
                vertex.at[k] = static_cast<int16_t>(S16(at + 2 * k));
            }
            for (int k = 0; k < 2; ++k) {
                vertex.st[k] = static_cast<int16_t>(S16(at + 8 + 2 * k));
            }
            for (int k = 0; k < 4; ++k) {
                vertex.color[k] = mData.at(at + 12 + k);
            }
            mModel.vertices.push_back(vertex);
        }
        mDone.resize(count);
        ReadLayout(Be32(4), 0, -1, false);
        if (mLook.shade) {
            Shade();
        }
        Check(mLow[0] <= mHigh[0], "nothing drawn");
        for (int k = 0; k < 3; ++k) {
            mModel.middle[k] = (mLow[k] + mHigh[k]) / 2.0f;
            mModel.extent = std::max(mModel.extent, static_cast<float>(mHigh[k] - mLow[k]));
        }
    }

  private:
    uint32_t Be16(size_t at) const {
        Check(at + 2 <= mData.size(), "read past the end");
        return (static_cast<uint32_t>(mData[at]) << 8) | mData[at + 1];
    }
    uint32_t Be32(size_t at) const {
        return (Be16(at) << 16) | Be16(at + 2);
    }
    int S16(size_t at) const {
        return static_cast<int16_t>(Be16(at));
    }
    void Check(bool ok, const char* what) const {
        if (!ok) {
            throw std::runtime_error(what);
        }
    }
    void Add(uint32_t w0, uint32_t w1) {
        mModel.commands.emplace_back(w0, w1);
    }

    float Float(size_t at) const {
        const uint32_t word = Be32(at);
        float value;
        std::memcpy(&value, &word, sizeof(value));
        return value;
    }

    // Which display lists there are, and which joint they move with. A choice of one can be
    // left out, and is unless the look has it. Of any other it is the first, or the second
    // if the look has it. A choice of four is eyes that blink.
    void ReadLayout(size_t at, int depth, int joint, bool eyes) {
        Check(depth < 16, "layout");
        while (true) {
            const uint32_t kind = Be32(at), next = Be32(at + 4);
            std::vector<uint32_t> branches;
            int moves = joint;
            bool blinks = eyes;
            switch (kind) {
                case 0x00:
                    branches = { Be16(at + 8) };
                    break;
                case 0x01:
                    branches = { Be16(at + 0x22), Be32(at + 0x24) };
                    break;
                case 0x02:
                    branches = { Be16(at + 8) >> 8 };
                    moves = static_cast<int>(Be16(at + 8) & 0xFF);
                    break;
                case 0x03:
                case 0x11:
                    ReadList(Be16(at + 8), joint, eyes);
                    break;
                case 0x16:
                case 0x18: // both: where joints meet
                    for (int k = 0; k < 6; ++k) {
                        if (const uint32_t list = Be16(at + 8 + 2 * k); k == 0 || list != 0) {
                            ReadList(list, joint, eyes);
                        }
                    }
                    break;
                case 0x06:
                    branches = { Be32(at + 8) };
                    break;
                case 0x08:
                    branches = { Be32(at + 0x1C) };
                    break;
                case 0x0C: {
                    const uint32_t count = Be16(at + 8), has = (mLook.parts >> (Be16(at + 10) & 31)) & 1;
                    const uint32_t which = count == 1 ? 0 : has;
                    if (which < count && (count > 1 || has != 0)) {
                        branches = { Be32(at + 12 + 4 * which) };
                        blinks = eyes || count >= 4;
                    }
                    break;
                }
                case 0x0D:
                    branches = { Be16(at + 0x14) };
                    break;
                case 0x0E:
                    branches = { Be16(at + 0x10) };
                    break;
                default: // where things are attached, and the like
                    break;
            }
            for (const uint32_t branch : branches) {
                if (branch != 0) {
                    ReadLayout(at + branch, depth + 1, moves, blinks);
                }
            }
            if (next == 0) {
                return;
            }
            at += next;
        }
    }

    // A display list, mostly as it is. How it is blended is up to who draws it.
    void ReadList(uint32_t first, int joint, bool eyes) {
        std::vector<int> before;
        for (size_t at = mLists + 8 * first;; at += 8) {
            const uint32_t w0 = Be32(at), w1 = Be32(at + 4);
            switch (w0 >> 24) {
                case 0xDF:
                    return;
                case 0x01: {
                    const uint32_t count = (w0 >> 12) & 0xFF, from = (w1 & 0xFFFFFF) / 16;
                    Check((w1 >> 24) == 1 && count <= 32 && from + count <= mModel.vertices.size(), "vertices");
                    for (uint32_t k = from; k < from + count; ++k) {
                        if (!mDone[k]) {
                            mDone[k] = true;
                            Pose(mModel.vertices[k], joint);
                            if (!eyes) {
                                Tint(mModel.vertices[k]);
                            }
                        }
                        for (int a = 0; a < 3; ++a) {
                            mLow[a] = std::min<int>(mLow[a], mModel.vertices[k].at[a]);
                            mHigh[a] = std::max<int>(mHigh[a], mModel.vertices[k].at[a]);
                        }
                    }
                    Add(w0, from);
                    for (uint32_t k = 0, slot = ((w0 & 0xFF) >> 1) - count; k < count; ++k) {
                        mSlots.at(slot + k) = from + k;
                    }
                    break;
                }
                case 0xFD: {
                    const size_t from = mTextures + (w1 & 0xFFFFFF);
                    // 2 is where they are. The others are for ones that change, and start as the first.
                    Check(((w1 >> 24) == 2 || ((w1 >> 24) >= 0xB && (w1 >> 24) <= 0xF)) && from + 0x20 <= mData.size(), "texture");
                    Add(w0, static_cast<uint32_t>(from));
                    break;
                }
                case 0xD7: // without the smaller copies of the texture that some have
                    Add((w0 & 0xFE) != 0 ? (w0 & 0xFF000000) | 2 : w0, w1);
                    break;
                case 0xDA: // some lists name their joints themselves
                    if ((w1 >> 24) == 5) {
                        before.push_back(joint);
                        joint = static_cast<int>((w1 & 0xFFFFFF) / 64);
                    }
                    break;
                case 0xD8: // back to the joint before, or the one this one hangs on
                    if (!before.empty()) {
                        joint = before.back();
                        before.pop_back();
                    } else if (joint >= 0) {
                        joint = Parent(joint);
                    }
                    break;
                case 0xF5: { // Tooie has several pictures and palettes in texture memory. SoH only looks for a
                             // palette where the palettes begin, so each is put at the start.
                    const uint32_t place = (w0 & 0x1FF) >= 0x100 ? 0x100 : 0;
                    Add((w0 & ~0x1FFu) | place, w1 & ~0x00F00000u);
                    break;
                }
                case 0xD9: // not which sides are drawn, nor the fog
                    Add(w0 | kSidesAndFog, w1 & ~kSidesAndFog);
                    break;
                case 0xE3:
                    if ((w0 & 0xFFFF) == 0x1001) {
                        Add(w0, w1);
                    }
                    break;
                case 0x05:
                case 0x06:
                    Add(w0, w1);
                    if (!eyes) {
                        AddNormal(w0);
                        if ((w0 >> 24) == 0x06) {
                            AddNormal(w1);
                        }
                    }
                    break;
                case 0xE6:
                case 0xE7:
                case 0xE8:
                case 0xF0:
                case 0xF2:
                case 0xF3:
                case 0xFA:
                case 0xFB:
                case 0xFC:
                    Add(w0, w1);
                    break;
                default:
                    break;
            }
        }
    }

    int Parent(int joint) const {
        const size_t joints = Be32(0x18);
        return joints == 0 ? -1 : S16(joints + 8 + 16 * joint + 14);
    }
    void Pose(CrossoverTooieModel::Vertex& vertex, int joint) const {
        const auto hangs = [this](int at) {
            return std::find(std::begin(mLook.limbs), std::end(mLook.limbs), at) != std::end(mLook.limbs);
        };
        while (joint > 0 && !hangs(joint)) {
            joint = Parent(joint);
        }
        if (joint <= 0) {
            return;
        }
        const size_t shoulder = Be32(0x18) + 8 + 16 * joint;
        const float x0 = Float(shoulder), y0 = Float(shoulder + 4);
        const float turn = x0 > 0 ? -kLimbTurn : kLimbTurn;
        const float x = vertex.at[0] - x0, y = vertex.at[1] - y0;
        vertex.at[0] = static_cast<int16_t>(std::lround(x0 + x * std::cos(turn) - y * std::sin(turn)));
        vertex.at[1] = static_cast<int16_t>(std::lround(y0 + x * std::sin(turn) + y * std::cos(turn)));
    }
    void AddNormal(uint32_t corners) {
        std::array<uint32_t, 3> at;
        for (int k = 0; k < 3; ++k) {
            at[k] = mSlots.at(((corners >> (16 - 8 * k)) & 0xFF) / 2);
        }
        const auto side = [&](int to, int axis) {
            return static_cast<float>(mModel.vertices.at(at[to]).at[axis] - mModel.vertices.at(at[0]).at[axis]);
        };
        for (const uint32_t vertex : at) {
            auto& normal = mNormals[vertex];
            for (int k = 0; k < 3; ++k) {
                const int a = (k + 1) % 3, b = (k + 2) % 3;
                normal[k] += side(1, a) * side(2, b) - side(1, b) * side(2, a);
            }
        }
    }
    // Lit a little from above and in front.
    void Shade() {
        for (const auto& [vertex, normal] : mNormals) {
            const float length = std::hypot(normal[0], normal[1], normal[2]);
            const float light = length == 0 ? 0 : (0.7f * normal[1] + 0.7f * normal[2]) / length;
            for (int k = 0; k < 3; ++k) {
                uint8_t& color = mModel.vertices[vertex].color[k];
                color = static_cast<uint8_t>(color * (0.75f + 0.25f * light));
            }
        }
    }
    void Tint(CrossoverTooieModel::Vertex& vertex) const {
        for (int k = 0; k < 3 && mLook.tint != 0xFFFFFF; ++k) {
            vertex.color[k] = static_cast<uint8_t>(vertex.color[k] * ((mLook.tint >> (16 - 8 * k)) & 0xFF) / 255);
        }
    }

    static constexpr uint32_t kSidesAndFog = 0x00010600;
    static constexpr float kLimbTurn = 1.13f; // from stretched out to hanging down

    CrossoverTooieModel& mModel;
    const std::vector<uint8_t>& mData;
    const CrossoverTooieLook& mLook;
    std::array<uint32_t, 128> mSlots{};                // the vertices that are loaded
    std::map<uint32_t, std::array<float, 3>> mNormals; // of each vertex, not yet of length 1
    std::vector<bool> mDone; // vertices that have their place and color
    size_t mLists = 0, mTextures = 0;
    std::array<int, 3> mLow{ 32767, 32767, 32767 }, mHigh{ -32768, -32768, -32768 };
};

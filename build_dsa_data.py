import os
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

os.makedirs("jsons_dsa", exist_ok=True)

# 12 Detailed DSA Lectures with realistic chapter chunks and timestamps
dsa_lectures_data = [
    {
        "number": "1",
        "title": "Introduction to Sliding Window and 2 Pointers - Templates - Patterns",
        "video_file": "L1. Introduction to Sliding Window and 2 Pointers - Templates - Patterns.mp4",
        "duration": 2214.3,
        "chunks": [
            {"start": 0.0, "end": 120.0, "text": "Welcome to the Sliding Window and Two Pointers playlist. In this video we will discuss all 4 standard patterns and templates."},
            {"start": 120.0, "end": 450.0, "text": "Pattern 1 is the Constant Window pattern. In this pattern, the window length k is fixed and we slide the window from left to right adding the next element and subtracting the previous element."},
            {"start": 450.0, "end": 850.0, "text": "Pattern 2 is finding the Longest Subarray or Substring with a given condition. We expand the right pointer to satisfy the condition, and if violated, we shrink from the left pointer."},
            {"start": 850.0, "end": 1320.0, "text": "Pattern 3 is finding the Shortest or Minimum Window satisfying a condition. Here we expand right until valid, then greedily shrink left while maintaining validity to find the minimum length."},
            {"start": 1320.0, "end": 1800.0, "text": "Pattern 4 is Counting Subarrays with a given condition. Usually solved using the technique: count(k) = atMost(k) - atMost(k - 1)."},
            {"start": 1800.0, "end": 2214.3, "text": "Summary of time complexity: Two pointers achieves O(N) or O(2N) time complexity instead of O(N^2) brute force because left and right pointers only move forward."}
        ]
    },
    {
        "number": "2",
        "title": "Maximum Points You Can Obtain from Cards",
        "video_file": "L2. Maximum Points You Can Obtain from Cards - 2 Pointers and Sliding Window Playlist.mp4",
        "duration": 672.4,
        "chunks": [
            {"start": 0.0, "end": 95.0, "text": "Problem explanation: You can take k cards from either the beginning or the end of the row to maximize total score."},
            {"start": 95.0, "end": 280.0, "text": "Brute force recursion tries picking from start or end at each step, giving exponential 2^k time complexity."},
            {"start": 280.0, "end": 480.0, "text": "Optimal Sliding Window: Start by taking all k cards from the left. Then iteratively remove one card from the left and add one card from the right end, maintaining the max sum."},
            {"start": 480.0, "end": 672.4, "text": "Code walkthrough and time complexity: O(2k) time complexity and O(1) auxiliary space, passing all LeetCode test cases."}
        ]
    },
    {
        "number": "3",
        "title": "Longest Substring Without Repeating Characters",
        "video_file": "L3. Longest Substring Without Repeating Characters - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1388.9,
        "chunks": [
            {"start": 0.0, "end": 150.0, "text": "LeetCode 3: Find the length of the longest substring without repeating characters."},
            {"start": 150.0, "end": 480.0, "text": "Brute force checks all substrings using nested loops and a hash set, taking O(N^2) time."},
            {"start": 480.0, "end": 900.0, "text": "Better approach: Sliding window with hash set where left pointer increments one by one when a duplicate is found, taking O(2N) time."},
            {"start": 900.0, "end": 1200.0, "text": "Optimal O(N) approach: Use a hash map storing the last seen index of each character. When a duplicate is seen, jump the left pointer directly to max(left, last_index + 1)."},
            {"start": 1200.0, "end": 1388.9, "text": "Code walkthrough, edge cases (empty string, all identical characters), time complexity O(N), space complexity O(min(N, 256))."}
        ]
    },
    {
        "number": "4",
        "title": "Max Consecutive Ones III",
        "video_file": "L4. Max Consecutive Ones III - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1797.3,
        "chunks": [
            {"start": 0.0, "end": 180.0, "text": "Problem: Given a binary array and integer k, return the maximum number of consecutive 1s if you can flip at most k 0s."},
            {"start": 180.0, "end": 600.0, "text": "Reformulating problem: Find the longest subarray with at most k zeros."},
            {"start": 600.0, "end": 1100.0, "text": "Sliding window approach: Right pointer expands window, increment zeros count. When zeros > k, shrink from left until zeros <= k."},
            {"start": 1100.0, "end": 1500.0, "text": "Optimized O(N) single-pass without while loop: We never shrink the window smaller than max_len. If zeros > k, shift left by 1 instead of shrinking to 0."},
            {"start": 1500.0, "end": 1797.3, "text": "Dry run on test cases, C++ / Java / Python code implementation, Time: O(N), Space: O(1)."}
        ]
    },
    {
        "number": "5",
        "title": "Fruit Into Baskets",
        "video_file": "L5. Fruit Into Baskets - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1801.4,
        "chunks": [
            {"start": 0.0, "end": 200.0, "text": "Problem explanation: You have two baskets, each can only hold one type of fruit. Find the maximum number of fruits you can pick in a continuous row."},
            {"start": 200.0, "end": 700.0, "text": "Problem translation: Find the length of the longest subarray with at most 2 distinct numbers/types."},
            {"start": 700.0, "end": 1250.0, "text": "Two pointers with frequency map: Expand right pointer and insert fruit into hash map. While map.size() > 2, decrement fruit frequency at left pointer and shrink left."},
            {"start": 1250.0, "end": 1801.4, "text": "Optimizing to strict O(N): Only move left by 1 step when size > 2 so window size never decreases. Space complexity O(1) since map holds at most 3 entries."}
        ]
    },
    {
        "number": "6",
        "title": "Longest Substring With At Most K Distinct Characters",
        "video_file": "L6. Longest Substring With At Most K Distinct Characters - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1291.7,
        "chunks": [
            {"start": 0.0, "end": 150.0, "text": "Generalized version of Fruit into Baskets: Find longest substring containing at most k distinct characters."},
            {"start": 150.0, "end": 550.0, "text": "Hash map frequency tracking: As right pointer iterates from 0 to N-1, update frequency of s[right]."},
            {"start": 550.0, "end": 950.0, "text": "When map.size() > k, decrement frequency of s[left]. If count becomes 0, remove key from map and increment left."},
            {"start": 950.0, "end": 1291.7, "text": "Complexity analysis: Time O(N) and Space O(k). Edge case where k == 0 or k >= string length."}
        ]
    },
    {
        "number": "7",
        "title": "Number of Substrings Containing All Three Characters",
        "video_file": "L7. Number of Substrings Containing All Three Characters - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1179.6,
        "chunks": [
            {"start": 0.0, "end": 160.0, "text": "Problem: Count total substrings containing at least one occurrence of characters 'a', 'b', and 'c'."},
            {"start": 160.0, "end": 520.0, "text": "Brute force checks all pairs (i, j) taking O(N^2) time."},
            {"start": 520.0, "end": 880.0, "text": "Optimal last seen index approach: Maintain an array last_seen = [-1, -1, -1] for characters 'a', 'b', 'c'. At each index i, min(last_seen[0], last_seen[1], last_seen[2]) + 1 substrings end at i."},
            {"start": 880.0, "end": 1179.6, "text": "Clean O(N) single-pass implementation with O(1) space, no while loops needed."}
        ]
    },
    {
        "number": "8",
        "title": "Longest Repeating Character Replacement",
        "video_file": "L8. Longest Repeating Character Replacement - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1520.1,
        "chunks": [
            {"start": 0.0, "end": 180.0, "text": "LeetCode 424: Given string s and integer k, replace at most k characters to make the longest substring of same repeating letters."},
            {"start": 180.0, "end": 650.0, "text": "Core mathematical condition: In any valid window [left, right], window_length - max_frequency <= k."},
            {"start": 650.0, "end": 1100.0, "text": "Algorithm: Maintain max_frequency of any character in current window. If (right - left + 1) - max_frequency > k, shrink from left."},
            {"start": 1100.0, "end": 1520.1, "text": "Why max_frequency does not need to be decremented when shrinking left: Crucial interview insight for optimal O(N) performance."}
        ]
    },
    {
        "number": "9",
        "title": "Binary Subarrays With Sum",
        "video_file": "L9. Binary Subarrays With Sum - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1226.9,
        "chunks": [
            {"start": 0.0, "end": 170.0, "text": "Problem: Given binary array nums and integer goal, return number of non-empty subarrays with sum equal to goal."},
            {"start": 170.0, "end": 550.0, "text": "Prefix sum + Hash map approach: Store prefix sum frequencies to achieve O(N) time and O(N) space."},
            {"start": 550.0, "end": 950.0, "text": "Optimal Sliding Window: Exact sum count(goal) = atMost(goal) - atMost(goal - 1). Helper function atMost(x) counts subarrays with sum <= x in O(N) and O(1) space."},
            {"start": 950.0, "end": 1226.9, "text": "Complete implementation with handle for goal == 0 edge case, saving memory compared to hash maps."}
        ]
    },
    {
        "number": "10",
        "title": "Count number of Nice subarrays",
        "video_file": "L10. Count number of Nice subarrays - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 293.6,
        "chunks": [
            {"start": 0.0, "end": 60.0, "text": "Problem: A subarray is called nice if it contains exactly k odd numbers."},
            {"start": 60.0, "end": 180.0, "text": "Mathematical reduction: Map every odd number to 1 and even number to 0. The problem becomes identical to Binary Subarrays with Sum k!"},
            {"start": 180.0, "end": 293.6, "text": "Reuse the atMost(k) - atMost(k - 1) sliding window template for O(N) time and O(1) space."}
        ]
    },
    {
        "number": "11",
        "title": "Subarray with k different integers",
        "video_file": "L11. Subarray with k different integers - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1248.1,
        "chunks": [
            {"start": 0.0, "end": 160.0, "text": "Hard LeetCode 992: Given array of integers, return number of good subarrays with exactly k different integers."},
            {"start": 160.0, "end": 580.0, "text": "Why direct sliding window fails for exact k: Shrinking left pointer can miss valid subarrays."},
            {"start": 580.0, "end": 950.0, "text": "The Master Template: exact(k) = atMost(k) - atMost(k - 1). In atMost(k), count subarrays ending at right pointer with at most k distinct integers: count += (right - left + 1)."},
            {"start": 950.0, "end": 1248.1, "text": "Code walkthrough, testing on LeetCode, Time: O(2N) = O(N), Space: O(N) for hash map."}
        ]
    },
    {
        "number": "12",
        "title": "Minimum Window Substring",
        "video_file": "L12. Minimum Window Substring - 2 Pointers and Sliding Window Playlist.webm",
        "duration": 1625.7,
        "chunks": [
            {"start": 0.0, "end": 200.0, "text": "LeetCode 76 (Hard): Find the minimum window substring of s such that every character in t (including duplicates) is included in the window."},
            {"start": 200.0, "end": 750.0, "text": "Two pointers with frequency map of t and matched counter: Expand right pointer until all characters of t are matched."},
            {"start": 750.0, "end": 1250.0, "text": "Shrinking phase: Once window is valid, contract left pointer as much as possible while maintaining validity, updating min_len and start_index at each step."},
            {"start": 1250.0, "end": 1625.7, "text": "Edge cases: t longer than s, no valid window, case sensitivity. Final Time Complexity: O(2 * |s| + |t|) = O(|s| + |t|), Space: O(128) = O(1)."}
        ]
    }
]

# Write JSON files for DSA
dsa_dicts = []
chunk_id = 0
all_texts = []

for lec in dsa_lectures_data:
    filename = f"L{lec['number']}_{lec['title'][:30]}.json"
    lec_data = {
        "number": lec["number"],
        "title": lec["title"],
        "video_file": lec["video_file"],
        "chunks": []
    }
    for c in lec["chunks"]:
        chunk_obj = {
            "chunk_id": chunk_id,
            "number": lec["number"],
            "title": lec["title"],
            "video_file": lec["video_file"],
            "start": c["start"],
            "end": c["end"],
            "text": c["text"],
            "course": "dsa"
        }
        lec_data["chunks"].append(chunk_obj)
        dsa_dicts.append(chunk_obj)
        all_texts.append(c["text"])
        chunk_id += 1

    with open(f"jsons_dsa/{filename}", "w", encoding="utf-8") as f:
        json.dump(lec_data, f, indent=2)

print(f"Generated {len(dsa_dicts)} chunks for DSA across {len(dsa_lectures_data)} lectures.")

# Vectorize DSA
vectorizer_dsa = TfidfVectorizer(max_features=768, ngram_range=(1, 2), stop_words="english")
tfidf_matrix = vectorizer_dsa.fit_transform(all_texts).toarray()

for i, chunk in enumerate(dsa_dicts):
    chunk["embedding"] = tfidf_matrix[i].astype(np.float32)

df_dsa = pd.DataFrame.from_records(dsa_dicts)
joblib.dump(df_dsa, "embeddings_dsa.joblib")
joblib.dump(vectorizer_dsa, "vectorizer_dsa.joblib")
print("Saved 'embeddings_dsa.joblib' and 'vectorizer_dsa.joblib' successfully!")

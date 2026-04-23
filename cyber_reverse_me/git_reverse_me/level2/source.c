#include <stdio.h>
#include <string.h>
#include <stdlib.h>

//00101108097098101114101
//delabere

void ok() { printf("Good job.\n"); }
void no() { printf("Nope.\n"); exit(1); }

int main() {
    char input[100];
    char final_word[10];
    char temp[4];
    int scanf_result;
    int i, j;

    printf("Please enter key: ");
    scanf_result = scanf("%s", input);

    // scanf must have read exactly 1 item
    if (scanf_result != 1) no();

    // First two characters must both be '0'
    if (input[1] != '0') no();   // -0x34(%ebp) check
    if (input[0] != '0') no();   // -0x35(%ebp) check

    // Flush stdout
    fflush(stdout);

    // Initialize final_word buffer (9 bytes zeroed)
    memset(final_word, 0, 9);

    // Hardcode first character
    final_word[0] = 'd';   // 0x64

    // Null byte written nearby (padding/alignment artifact)
    // movb $0x0, -0x36(%ebp)

    i = 2;   // start reading input from index 2
    j = 1;   // start writing final_word from index 1

    // Loop: while strlen(final_word) < 8 OR i < strlen(input)
    while ((strlen(final_word) < 8) || (i < (int)strlen(input))) {

        // Read 3 chars from input at position i
        temp[0] = input[i];
        temp[1] = input[i + 1];
        temp[2] = input[i + 2];
        temp[3] = '\0';

        // Convert to int, store as char in final_word
        final_word[j] = (char)atoi(temp);

        i += 3;
        j += 1;
    }

    // Null-terminate final_word
    final_word[j] = '\0';

    // Compare against hardcoded string
    if (strcmp(final_word, "delabere") == 0) {
        ok();
    } else {
        no();
    }

    return 0;
}
/* A test that passes, or fails in one chosen way, so that run.py can see zsim report each. */
#include <zephyr/ztest.h>

#ifndef BUG
#define BUG 0
#endif

ZTEST_SUITE(check, NULL, NULL, NULL, NULL, NULL);

ZTEST(check, test_one)
{
	static char buf[4];
	volatile int past = 4;

	if (BUG == 2) {
		buf[past] = 1; /* outside the array */
	}
	while (BUG == 3) {
		k_msleep(100); /* never ends */
	}
	zassert_equal(buf[0], BUG == 1 ? 1 : 0);
}

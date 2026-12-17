<?php
// Pure unit example: run php tests/unit/test_helpers.php
function assert_true($c,$m){ if(!$c){ fwrite(STDERR,"FAIL $m\n"); exit(1);} echo "PASS $m\n"; }
assert_true(2*2===4,'arithmetic sanity');
assert_true(strpos('chilly-red','chilly')===0,'brand slug');
echo "unit ok\n";

// Not run directly. Used by:  python repair_loop.py --mock
// The specification the model is NOT allowed to change.
// repair_loop.py pastes the model's body directly under these lines.
method BinarySearch(a: array<int>, key: int) returns (i: int)
  requires forall j, k :: 0 <= j < k < a.Length ==> a[j] <= a[k]
  ensures 0 <= i ==> i < a.Length && a[i] == key
  ensures i < 0 ==> forall j :: 0 <= j < a.Length ==> a[j] != key

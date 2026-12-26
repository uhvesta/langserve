package x

/*
#define STMT 0x01
enum { ROW = 4 };
*/
import "C"

const (
	TraceStmt = uint32(C.STMT)
	TraceRow  = uint32(C.ROW)
)

var _ = TraceStmt | TraceRow

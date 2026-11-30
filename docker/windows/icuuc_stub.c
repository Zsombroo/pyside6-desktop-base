/*
 * Build-time stand-in for the Windows system library icuuc.dll.
 *
 * PySide6's Qt6Core.dll imports 20 ucnv_* (ICU charset converter) functions
 * from icuuc.dll, which Windows 10 1903+ ships in System32 but Wine does not.
 * Without it Qt6Core.dll cannot load under Wine (STATUS_DLL_NOT_FOUND), so
 * neither lrelease nor PyInstaller's PySide6 hooks can run.
 *
 * Qt only uses these functions for text encodings it does not implement
 * itself (UTF-8/16/32 and Latin-1 are built in). This stub reports every
 * converter as unsupported, which Qt handles as "encoding not available".
 *
 * It is installed only into the Wine prefix of the build image. It must NOT
 * be shipped: on real Windows Qt uses the system icuuc.dll. The Dockerfile
 * fails the build if it ends up inside the executable.
 *
 * Signatures follow ICU's unicode/ucnv.h and ucnv_err.h (opaque types as
 * void *).
 */

#include <stddef.h>
#include <stdint.h>

#ifdef _WIN32
#define ICU_STUB __declspec(dllexport)
#else
#define ICU_STUB __attribute__((visibility("default")))
#endif

typedef int UErrorCode;      /* enum UErrorCode */
typedef uint16_t UChar;
typedef int32_t UChar32;
typedef int8_t UBool;
typedef int UConverterCallbackReason;
typedef void (*UConverterFromUCallback)(void);
typedef void (*UConverterToUCallback)(void);

enum { U_UNSUPPORTED_ERROR = 16 };

static void unsupported(UErrorCode *err)
{
    if (err != NULL && *err <= 0) { /* U_SUCCESS(*err) */
        *err = U_UNSUPPORTED_ERROR;
    }
}

ICU_STUB void *ucnv_open(const char *name, UErrorCode *err)
{
    (void)name;
    unsupported(err);
    return NULL;
}

ICU_STUB void ucnv_close(void *conv) { (void)conv; }

ICU_STUB void ucnv_reset(void *conv) { (void)conv; }

ICU_STUB int32_t ucnv_countAvailable(void) { return 0; }

ICU_STUB const char *ucnv_getAvailableName(int32_t n)
{
    (void)n;
    return NULL;
}

ICU_STUB const char *ucnv_getStandardName(const char *name, const char *standard,
                                          UErrorCode *err)
{
    (void)name;
    (void)standard;
    unsupported(err);
    return NULL;
}

ICU_STUB const char *ucnv_getName(const void *conv, UErrorCode *err)
{
    (void)conv;
    unsupported(err);
    return NULL;
}

ICU_STUB int8_t ucnv_getMaxCharSize(const void *conv)
{
    (void)conv;
    return 1;
}

ICU_STUB int32_t ucnv_fromUCountPending(const void *conv, UErrorCode *err)
{
    (void)conv;
    unsupported(err);
    return 0;
}

ICU_STUB int32_t ucnv_toUCountPending(const void *conv, UErrorCode *err)
{
    (void)conv;
    unsupported(err);
    return 0;
}

ICU_STUB void ucnv_fromUnicode(void *conv, char **target, const char *targetLimit,
                               const UChar **source, const UChar *sourceLimit,
                               int32_t *offsets, UBool flush, UErrorCode *err)
{
    (void)conv; (void)target; (void)targetLimit; (void)source;
    (void)sourceLimit; (void)offsets; (void)flush;
    unsupported(err);
}

ICU_STUB void ucnv_toUnicode(void *conv, UChar **target, const UChar *targetLimit,
                             const char **source, const char *sourceLimit,
                             int32_t *offsets, UBool flush, UErrorCode *err)
{
    (void)conv; (void)target; (void)targetLimit; (void)source;
    (void)sourceLimit; (void)offsets; (void)flush;
    unsupported(err);
}

ICU_STUB void ucnv_getFromUCallBack(const void *conv, UConverterFromUCallback *action,
                                    const void **context)
{
    (void)conv;
    if (action != NULL) *action = NULL;
    if (context != NULL) *context = NULL;
}

ICU_STUB void ucnv_getToUCallBack(const void *conv, UConverterToUCallback *action,
                                  const void **context)
{
    (void)conv;
    if (action != NULL) *action = NULL;
    if (context != NULL) *context = NULL;
}

ICU_STUB void ucnv_setFromUCallBack(void *conv, UConverterFromUCallback newAction,
                                    const void *newContext,
                                    UConverterFromUCallback *oldAction,
                                    const void **oldContext, UErrorCode *err)
{
    (void)conv; (void)newAction; (void)newContext;
    if (oldAction != NULL) *oldAction = NULL;
    if (oldContext != NULL) *oldContext = NULL;
    unsupported(err);
}

ICU_STUB void ucnv_setToUCallBack(void *conv, UConverterToUCallback newAction,
                                  const void *newContext,
                                  UConverterToUCallback *oldAction,
                                  const void **oldContext, UErrorCode *err)
{
    (void)conv; (void)newAction; (void)newContext;
    if (oldAction != NULL) *oldAction = NULL;
    if (oldContext != NULL) *oldContext = NULL;
    unsupported(err);
}

ICU_STUB void ucnv_cbFromUWriteUChars(void *args, const UChar **source,
                                      const UChar *sourceLimit, int32_t offsetIndex,
                                      UErrorCode *err)
{
    (void)args; (void)source; (void)sourceLimit; (void)offsetIndex;
    unsupported(err);
}

ICU_STUB void ucnv_cbToUWriteUChars(void *args, const UChar *source, int32_t length,
                                    int32_t offsetIndex, UErrorCode *err)
{
    (void)args; (void)source; (void)length; (void)offsetIndex;
    unsupported(err);
}

ICU_STUB void UCNV_FROM_U_CALLBACK_SUBSTITUTE(const void *context, void *fromUArgs,
                                              const UChar *codeUnits, int32_t length,
                                              UChar32 codePoint,
                                              UConverterCallbackReason reason,
                                              UErrorCode *err)
{
    (void)context; (void)fromUArgs; (void)codeUnits; (void)length;
    (void)codePoint; (void)reason;
    unsupported(err);
}

ICU_STUB void UCNV_TO_U_CALLBACK_SUBSTITUTE(const void *context, void *toUArgs,
                                            const char *codeUnits, int32_t length,
                                            UConverterCallbackReason reason,
                                            UErrorCode *err)
{
    (void)context; (void)toUArgs; (void)codeUnits; (void)length; (void)reason;
    unsupported(err);
}

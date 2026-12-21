// From the repository root, run
// cc tools/generate-icc.c -llcms2 -o /tmp/generate-icc && /tmp/generate-icc
#include <lcms2.h>
#include <stdio.h>

static int preset(const char *name, double red, double green, double blue) {
    char path[128], description[64];
    snprintf(path, sizeof path, "shell/assets/icc/%s.icc", name);
    snprintf(description, sizeof description, "Flamenco sRGB (%s)", name);
    cmsHPROFILE profile = cmsCreate_sRGBProfile();
    cmsMLU *label = cmsMLUalloc(NULL, 1);
    if (!profile || !label || !cmsMLUsetASCII(label, "en", "US", description)
        || !cmsWriteTag(profile, cmsSigProfileDescriptionTag, label))
        return 1;
    cmsMLUfree(label);

    // Apply channel gains after the sRGB transform, in device space.
    double gains[] = {red, green, blue};
    if (red != 1 || green != 1 || blue != 1) {
        cmsToneCurve *curves[3];
        for (int c = 0; c < 3; c++) {
            cmsUInt16Number table[256];
            for (int i = 0; i < 256; i++)
                table[i] = (cmsUInt16Number)(257 * i * gains[c] + 0.5);
            curves[c] = cmsBuildTabulatedToneCurve16(NULL, 256, table);
            if (!curves[c]) return 1;
        }
        if (!cmsWriteTag(profile, cmsSigVcgtTag, curves)) return 1;
        for (int c = 0; c < 3; c++) cmsFreeToneCurve(curves[c]);
    }
    int saved = cmsSaveProfileToFile(profile, path);
    cmsCloseProfile(profile);
    return !saved;
}

int main(void) {
    return preset("neutral", 1, 1, 1)
        || preset("warm", 1, 0.94, 0.84)
        || preset("night", 1, 0.82, 0.63)
        || preset("cool", 0.90, 0.96, 1)
        || preset("ice", 0.79, 0.90, 1);
}

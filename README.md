#  Broken String Biosciences Bioinformatician pre-interview coding test

Hi Broken String Team,

This is my submission for the Bioinformatician coding test. I've put together a nextflow pipeline, performing: 

Filter -> Intersect -> Normalising -> Combining

Python files exist in ./bin for Filtering and Normalising. Intersecting is performed by bedtools.

A Dockerfile is provided to build the base image including a fixed Python stack and bedtools

analysis.ipynb is provided to perform the relevant downstream analysis

## Questions
1.	Which of the samples are likely to be controls or treated?

Likely Samples 1-8 are control, and 9-16 are treated

2.	Are there any you are uncertain of?

Sample 13 is the most uncertain. K-means assigns it to the control group, but it has 2 AsiSI overlaps which is more than expected from random endogenous breaks

3.	Can you explain the samples in the uncertain group?

Sample 13 has the lowest total filtered-break count of any sample (1,583), so possible significant variance after normalisation. Maybe sample QC issues. (Claude suggests incomplete 4OHT exposure, or chromatin accessibility at chr21 AsiSI sites being unfavourable in that particular run).

4.	Of all the possible AsiSI sites described in the chr21_AsiSI_sites.t2t.bed file what is the maximum percentage observed in a single sample?

5.63% — Sample 9 and Sample 15


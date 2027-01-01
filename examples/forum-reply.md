# Example: forum reply

All people, products, communities and details here are fictional.

## Context

On the Rowkeepers forum, a member called dunlin_42 asks why ZIP codes such as 02134 turn into 2134 when they open a CSV file in Gridwell, a spreadsheet app. Another member, Oskar, suggests a five-digit number format.

The person replying, Priya, works on Tallyfern, a paid tool for cleaning up CSV files. The forum allows AI-assisted replies that the poster has checked, and it requires vendors to disclose their affiliation.

Facts available to the writer:

- Opening a CSV directly in Gridwell converts the column to numbers. The CSV file itself doesn't change unless it is saved over.
- Gridwell's import screen is under File > Import, and each column there can be set to Text.
- Oskar's format shows the missing zero, but the cell still holds the number 2134. An export from Gridwell writes that stored number.

## Before

> Great question! This is a very common pain point in today's data landscape. Unfortunately, Oskar's answer is simply wrong.
>
> You should check out Tallyfern! It's a robust, seamless and powerful solution that makes CSV headaches a thing of the past. 🚀
>
> Hope this helps! Feel free to DM me to learn more!

## After

> Your zeros are probably still in the original file. Gridwell drops them when it opens a CSV directly, because it reads the column as numbers.
>
> To keep them:
>
> 1. Close the file without saving.
> 2. In Gridwell, go to File > Import and choose the CSV.
> 3. Set the ZIP column to Text, then finish the import.
>
> Oskar's number format is a good fix if you only need the sheet to look right or print correctly. It won't carry over if you export the data again, since the cell still holds 2134.
>
> If you've already saved over the CSV, you'll need a fresh copy from wherever the file came from.
>
> Disclosure: I work on Tallyfern, which cleans up CSV files. You don't need it for this, because the import screen does the job.

## What the gate caught

- The first draft never answered the question. The reply now works without buying, clicking or messaging anyone.
- It recommended Tallyfern without saying that Priya works on it, which breaks the forum's rule. The disclosure is now in the post.
- "Simply wrong" was rude and inaccurate. Oskar gets credit for the case where the format works, followed by its limit.
- The rewrite is careful about one thing Priya can't see: whether the original file was saved over.

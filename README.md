<h3> Huffman_Compressor-Test</h3>
Making a compressor from a class project based on huffman's type of compression.
<br>In fact, it seems to behave right.
<br>The updates to come will be as corrections from tests.
<br>There may not be much corrections.
<br>
<br><h4>How to use it ?</h4>
<b>1.</b> calling the compressor with a file encoded in <b><i>utc-8</i></b> (not tested anything higher yet) : <code>python huffman.py "file"</code>, it will creat a compressed file, ending with <i>".hlex"</i>.
<br><b>2.</b> you can then decrypt the file to his origin form with : <code>python huffman.py "file".hlex (anything)</code> ,<br> it will create an file from the reconstruction of the compressed file.
<br>adding something else will tell the program to decompress.
<br>
<br>
<details>
<summary>How the compression works, in a nutshell.</summary>
    <b>1.</b>-Read and count trought every character in the file, as a (not sorted) <i>dictionnary</i>.
    <br><br><b>2.</b>-With their count as pounds, in a list, (<code>[(count1,c1),(count2,c2)]</code>) it sortes the characters and creates a <i>binary-tree like entity</i> made of tuples, following Huffman's method.(I think. See the "fromPoundTo_Tree" function)
    <br><br><b>3.</b>-The tree is first encoded in a <i>bit-like array</i> recursively with <b>1 for a node and 0 for a leaf</b>. Then the <i>'BList'</i> is encoded to <i><b>bytes</b></i>.
    <br><br><b>4.</b>-All the characters are extracted from the <i>tree</i> entity, with their <i>codes</i>, wich is the path to their position in the tree, in a <i>'Blist'</i>. (I was not aware it is a package python. Sorry. I meant binary list)
    <br><br><b>5.</b>As the characters are taken in the order they appear in the <i>tree</i>, it encodes the <i>keys</i> of the <i>dictionnary</i> as <i><b>bytes</b></i>.
    <br><br><b>5.</b>-The text is encoded, with the help of the <i>codes' dictionnary</i> and stored in a <i>'Blist'</i>.
    <br><br><b>6.</b>-<b>Critical</b>The lenght of this <i>'Blist'</i> is pre-calculed to define the length of the 'end-of-file-Corruption'. Adds 3 to total length and add the <i>offset</i> at the begining of the phase.
    <br>(i tried optimising theses 2, see parseTextTo_bytes function)
    <br><br><b>7.</b>-Encodes the 'Content' <i>'Blist'</i> into <i><b>bytes</b></i> and end the data by adding 0 to the end of the last written byte.
    <br><br><b>8.</b>-Finaly saves the new file.
<br><br><b>To add more context :</b> Some variables are passed down in the process to know at wich point to write the 'byte' (bit-wise operations on integers)
</details>

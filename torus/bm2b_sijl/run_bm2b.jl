using StructuralIdentifiability
const OUTFILE = "sijl_results.tsv"
for f in readlines("manifest.txt")
    isempty(f) && continue
    println("== ", f); flush(stdout)
    try
        include(f)
    catch e
        open(OUTFILE, "a") do io
            println(io, replace(f, ".jl" => ""), "\t__error__\t", first(sprint(showerror, e), 300))
        end
    end
end
println("ALL DONE")

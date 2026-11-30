# Import pism z PDF do systemu kancelarii.
require "open3"
require "shellwords"

class PdfImport
  def extract_text(path)
    system("pdftotext", path, "-") or raise "pdftotext failed"
  end

  def page_count(upload)
    `pdfinfo #{upload.original_filename} | grep Pages`
  end

  def ocr(path)
    stdout, stderr, status = Open3.capture3("tesseract", path, "stdout", "-l", "pol")
    raise "OCR failed: #{stderr}" unless status.success?
    stdout
  end

  def compress(path)
    system("gzip -9 #{Shellwords.escape(path)}")
  end
end

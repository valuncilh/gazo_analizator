# Публикация одной версии в существующем репозитории

Команды рассчитаны на Bash в CachyOS/Linux. GitHub-репозиторий остаётся прежним; создаётся новая история ветки `main` из чистого комплекта. Старые ветки удаляются только после проверки опубликованной версии. Не выполнять эти действия в старой рабочей копии с несохранёнными изменениями.

## 1. Резервная копия

Из каталога, где распакована папка `gazo_analizator_release`:

```bash
 git clone --mirror https://github.com/valuncilh/gazo_analizator.git gazo_analizator-backup.git
 git -C gazo_analizator-backup.git fsck --full
 git -C gazo_analizator-backup.git for-each-ref --format='%(refname)' refs/heads refs/tags
```

Сохранить эту папку вне нового проекта. Если резервное копирование не удалось, не продолжать. При наличии локальных непубликованных изменений отдельно сохранить старую рабочую копию.

## 2. Проверка нового комплекта

```bash
cd gazo_analizator_release
python3 tools/check_project.py --baseline
```

Проверить открытие KiCad и FreeCAD по `OPEN_PROJECT.md`. При установленном KiCad 10 выполнить:

```bash
python3 tools/export_gerbers.py
```

Проверить результат в GerbView. Закрыть CAD-программы. Если сделаны изменения в исходниках, согласовать их с чертежами. После экспорта Gerber или изменения файлов обновить контрольные суммы командой ниже (в корне проекта, до git init):

```bash
find . -type f ! -name SHA256SUMS ! -path './.git/*' -print0 | sort -z | xargs -0 sha256sum | sed 's#  \./#  #' > SHA256SUMS
python3 tools/check_project.py --baseline
```

## 3. Новый единственный коммит

```bash
git init -b main
git add .
git status --short
git commit -m "Сигнализатор утечки газа: итоговый комплект КД"
git remote add origin https://github.com/valuncilh/gazo_analizator.git
```

Проверить список веток:

```bash
git ls-remote --heads origin
```

Если `main` на сервере отсутствует, достаточно `git push -u origin main`. Если существует, команда ниже заменит её содержимое и историю, проверяя, что ветка не изменилась после считывания её SHA. Запускать только после резервного копирования и только в новом репозитории.

```bash
old_main=$(git ls-remote --heads origin refs/heads/main | awk '{print $1}')
git push -u --force-with-lease="refs/heads/main:$old_main" origin main
```

При ошибке авторизации использовать свой обычный настроенный SSH-ключ или GitHub CLI (`gh auth login`, `gh auth setup-git`). При запрете обновления проверить правила защиты веток; не применять безусловный `--force`.

## 4. Главная ветка

На GitHub открыть Settings → Default branch, выбрать `main` и подтвердить изменение. Проверить README, PDF и возможность скачивания ZIP именно с `main`. При желании в About указать: «Курсовой проект МАИ: сигнализатор утечки газа. РПЗ, КД, KiCad и FreeCAD».

## 5. Удаление старых веток

Ещё раз получить список `git ls-remote --heads origin`. После визуальной проверки, что `main` является веткой по умолчанию, удалить каждую ненужную ветку через GitHub → Branches либо командами:

```bash
git push origin --delete analysis/vendor-behavioral-reconciliation
```

Пример относится к обнаруженной ранее рабочей ветке. Другие имена брать из вывода команды, не угадывать. Для удаления всех веток, кроме `main`, после проверки списка можно выполнить следующий блок в Bash:

```bash
set -euo pipefail
branches=$(git ls-remote --heads origin)
printf '%s\n' "$branches"
read -r -p 'Удалить все ветки кроме main? Напишите DELETE: ' answer
if [ "$answer" = DELETE ]; then
  while IFS=$'\t' read -r sha ref; do
    branch=${ref#refs/heads/}
    if [ -n "$branch" ] && [ "$branch" != main ]; then
      git push origin --delete "$branch"
    fi
  done <<< "$branches"
fi
git ls-remote --heads origin
```

Итоговый вывод должен содержать только `refs/heads/main`. Старые теги и релизы, если они существуют, могут ссылаться на старую историю — проверить `git ls-remote --tags origin` и страницу Releases, удалять только после резервного копирования. Это не гарантирует физического удаления всех старых объектов GitHub (PR, кэш и ранее скачанные копии могут сохранить их).

## 6. Контроль чистого скачивания

```bash
cd ..
git clone --single-branch --branch main https://github.com/valuncilh/gazo_analizator.git gazo_check
cd gazo_check
python3 tools/check_project.py
```

Открыть README, РПЗ PDF, KiCad PRO и FCStd. Преподавателю достаточно отправить ссылку на корень репозитория: документы и превью доступны через README; Code → Download ZIP скачивает полный комплект. Не хранить резервную копию `.git` или прежние архивы в новом репозитории.
